import os
import numpy as np
import tensorflow as tf
from tensorflow import keras as K
from tensorflow.keras import Model
from tensorflow.keras.layers import Dense
from tensorflow.keras import initializers
from tensorflow.keras.regularizers import l2
from typing import Optional
import custom_transform
from DFTlayer import DFTLayer


class ModelCreator:
    """
    Build a two-head Keras model for local-hybrid training:
      Head #1 (DFTLayer):  [e_xc, LMF_x, LMF_MP2]
      Head #2 (raw NN):    NN outputs (LMF_x, LMF_MP2) before DFTLayer

    Inputs
    ------
    - inputs:          (batch, num_inputs)   → features for the NN (your 2N × n_feat)
    - features_input:  (batch, 15)           → fixed per-grid DFT features for XC

    Notes
    -----
    - 'linear_scaling' controls post-activation rescaling of NN outputs:
        * 'm1p1': map (0,1) → (-1,1) via 2x-1
        * 'm0p1': leave as-is (0..1) or whatever activation yields
    - If 'corr_train' is True, correlation parameters (scal_opp, scal_ss, c_opp, c_ss)
      are trainable inside DFTLayer; otherwise they’re frozen.
    """

    def __init__(
        self,
        num_inputs: int,
        input_squeeze: Optional[str],
        number_of_layers: int,
        hidden_units: int,
        activation_function_hidden: str,
        activation_function_output: str,
        l2_ratio: float,
        x_model: str,
        c_model: str,
        nlx: float = 1.0,
        scal_opp: np.ndarray = 1.0,
        scal_ss: np.ndarray = 1.0,
        c_ss: float = 0.038,
        c_opp: float = 0.0031,
        seed: int = 42,
        corr_train: bool = False,
        rs_model: bool = False,
        linear_scaling: str = 'm0p1',
        restart: Optional[str] = None,
        qac=None
    ):
        """
        Store all hyperparameters; the actual model graph is built in create_model().
        """
        self.num_inputs = num_inputs
        self.input_squeeze = input_squeeze
        self.number_of_layers = number_of_layers
        self.hidden_units = hidden_units
        self.activation_function_hidden = activation_function_hidden
        self.activation_function_output = activation_function_output
        self.l2_ratio = l2_ratio
        self.nlx = nlx
        self.scal_opp = scal_opp
        self.scal_ss = scal_ss
        self.c_ss = c_ss
        self.c_opp = c_opp
        self.corr_train = corr_train
        self.x_model = x_model
        self.c_model = c_model
        self.seed = seed
        self.rs_model = rs_model
        self.restart = restart
        self.qac = qac
        self.linear_scaling = linear_scaling

    def _set_seed(self):
        """
        Make runs deterministic-ish across TF/Keras initializers.
        (Does not freeze cuDNN/cublas kernels, but helps reproducibility.)
        """
        try:
            tf.keras.utils.set_random_seed(self.seed)
        except Exception:
            # For older TFs that don’t have set_random_seed
            np.random.seed(self.seed)
            tf.random.set_seed(self.seed)

    def create_model(self) -> Model:
        # ------------------------------------------------------------------
        # 0) Seeding for reproducible initializers
        # ------------------------------------------------------------------
        self._set_seed()

        # ------------------------------------------------------------------
        # 1) Define inputs
        #    - 'inputs' are the NN’s own features
        #    - 'features_input' are the fixed 15 DFT features for the XC kernel
        # ------------------------------------------------------------------
        inputs = tf.keras.Input(shape=(self.num_inputs,), name="nn_input")
        features_input = tf.keras.Input(shape=(15,), name="features_input")

        # ------------------------------------------------------------------
        # 2) Optional input transforms (same shape out as in)
        # ------------------------------------------------------------------
        x = inputs
        if self.input_squeeze is None:
            x = custom_transform.NoneTransform()(x)
        elif self.input_squeeze == "SignedLogTransform":
            x = custom_transform.SignedLogTransform()(x)
        elif self.input_squeeze == "AbsLogTransform":
            x = custom_transform.AbsLogTransform()(x)
        else:
            # Unknown keyword → leave identity; keeps backward compatibility.
            x = custom_transform.NoneTransform()(x)

        # ------------------------------------------------------------------
        # 3) Hidden stack: (number_of_layers - 1) with chosen activation + L2
        # ------------------------------------------------------------------
        for _ in range(self.number_of_layers - 1):
            x = Dense(
                self.hidden_units,
                activation=self.activation_function_hidden,
                kernel_initializer=initializers.glorot_uniform(seed=self.seed),
                kernel_regularizer=l2(self.l2_ratio),
                dtype='float32'
            )(x)

        # ------------------------------------------------------------------
        # 4) Two-unit head (LMF_x, LMF_MP2) before DFT physics layer
        #    Its activation controls the raw range (e.g., sigmoid → 0..1)
        # ------------------------------------------------------------------
        x = Dense(
            2,
            activation=self.activation_function_output,
            kernel_regularizer=l2(self.l2_ratio),
            kernel_initializer=initializers.glorot_uniform(seed=self.seed),
            dtype='float32',
            name="nn_head"
        )(x)

        # Optional linear rescaling of the two LMFs
        if self.linear_scaling == 'm1p1':
            # Map 0..1 → -1..1
            x = 2.0 * x - 1.0
        elif self.linear_scaling == 'm0p1':
            # Identity (keep as produced by the activation)
            pass
        else:
            # Future options could be added here (e.g., clamp, tanh scaling, etc.)
            pass

        # ------------------------------------------------------------------
        # 5) Physics layer: compute e_xc and pass along the two LMFs
        #    Output shape: (batch, 3) = [e_xc, LMF_x, LMF_MP2]
        # ------------------------------------------------------------------
        dft_out = DFTLayer(
            name='dft_layer',
            scal_opp=self.scal_opp,
            scal_ss=self.scal_ss,
            c_ss=self.c_ss,
            c_opp=self.c_opp,
            nlx=self.nlx,
            train=self.corr_train,
            x_model=self.x_model,
            c_model=self.c_model,
            rs_model=self.rs_model,
            qac=self.qac
        )([x, features_input])

        # ------------------------------------------------------------------
        # 6) Build the multi-output model
        #     outputs[0] = dft_out  = [e_xc, LMF_x, LMF_MP2]
        #     outputs[1] = x        = raw NN LMFs (post-rescale), shape (batch,2)
        # ------------------------------------------------------------------
        model = Model(
            inputs=[inputs, features_input],
            outputs=[dft_out, x],
            name="nLMF_with_DFTLayer"
        )

        # ------------------------------------------------------------------
        # 7) Optional: restore weights (skip_mismatch True to survive shape tweaks)
        # ------------------------------------------------------------------
        if self.restart and os.path.isfile(self.restart):
            print(f"[info] restoring weights from {self.restart}")
            model.load_weights(self.restart, skip_mismatch=True)
        else:
            print("[info] no restart file supplied – training from scratch")

        # You compile externally to keep full control over losses/weights/optimizer.
        # Example (outside):
        #   model.compile(
        #       optimizer=K.optimizers.Adam(learning_rate=1e-3),
        #       loss=[loss_xc, loss_nlmf],
        #       loss_weights=[1.0, 0.0],   # if you only train via XC loss initially
        #   )

        return model
