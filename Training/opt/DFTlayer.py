import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import Layer
from dft import make_exc_density_calc


class DFTLayer(Layer):
    """
    Keras layer that turns NN local-mixing outputs + grid features into:
      [ e_xc_density , LMF_x , LMF_MP2 ]

    - e_xc_density is computed pointwise using your DFT kernel
      (PBE exchange ± range-sep, B95/B97 correlation, QAC, etc.)
    - LMF_x and LMF_MP2 are simply passed through for downstream losses.

    Inputs
    ------
    inputs = (nn_output, features)
      nn_output: (batch, 2)   columns = [LMF_x, LMF_MP2]
      features:  (batch, 15)  your standard per-grid feature set

    Output
    ------
    (batch, 3) with columns [e_xc, LMF_x, LMF_MP2]
    """

    def __init__(
        self,
        scal_opp: np.ndarray,   # opposite-spin scaling polynomial (B97) or scalar (B95)
        scal_ss:  np.ndarray,   # same-spin scaling polynomial (B97) or scalar (B95)
        c_opp:    float,        # OS damping parameter
        c_ss:     float,        # SS damping parameter
        nlx:      float,        # GGA/LDA exchange mixing in PBE-x
        train:    bool,         # whether DFT params are trainable
        x_model:  str,          # 'PBE'
        c_model:  str,          # 'B95' or 'B97'
        rs_model: bool,         # range-separated exchange on/off
        qac,                     # QAC tuple: ('Pade'| 'Erf' | other, ...)
        **kwargs
    ):
        super().__init__(**kwargs)

        # Store initial values (kept for serialization / re-build)
        self.initial_scal_opp = scal_opp
        self.initial_scal_ss  = scal_ss
        self.initial_c_opp    = c_opp
        self.initial_c_ss     = c_ss
        self.initial_nlx      = nlx

        # Flags & functional choices
        self.trainable_params = train
        self.x_model = x_model
        self.c_model = c_model
        self.rs_model = rs_model
        self.qac = qac

        # Will be created in build()
        self.scal_opp = None
        self.scal_ss  = None
        self.c_opp    = None
        self.c_ss     = None
        self.nlx      = None

        # Cache for the compiled TF function to avoid recreating it in every call
        self.exc_density_calc = None

    def build(self, input_shape):
        """
        Create tf.Variables for DFA parameters.
        Shapes:
          - scal_opp: (k,)  (B95: k=1; B97: polynomial coefficients)
          - scal_ss:  (k,)
          - c_opp:    (1,)
          - c_ss:     (1,)
          - nlx:      (1,)  (kept non-trainable by default)
        """
        # Opposite-spin scaling factors (array)
        self.scal_opp = self.add_weight(
            name='scal_opp',
            shape=(len(self.initial_scal_opp),),
            initializer=tf.constant_initializer(self.initial_scal_opp),
            trainable=self.trainable_params
        )

        # Same-spin scaling factors (array)
        self.scal_ss = self.add_weight(
            name='scal_ss',
            shape=(len(self.initial_scal_ss),),
            initializer=tf.constant_initializer(self.initial_scal_ss),
            trainable=self.trainable_params
        )

        # Opposite-spin correlation parameter (float)
        self.c_opp = self.add_weight(
            name='c_opp',
            shape=(1,),
            initializer=tf.constant_initializer(self.initial_c_opp),
            trainable=self.trainable_params
        )

        # Same-spin correlation parameter (float)
        self.c_ss = self.add_weight(
            name='c_ss',
            shape=(1,),
            initializer=tf.constant_initializer(self.initial_c_ss),
            trainable=self.trainable_params
        )

        # Exchange mixing fraction (non-trainable here)
        self.nlx = self.add_weight(
            name='nlx',
            shape=(1,),
            initializer=tf.constant_initializer(self.initial_nlx),
            trainable=False
        )

        # Build the XC density function once and cache it
        self.exc_density_calc = make_exc_density_calc(
            x_model=self.x_model,
            c_model=self.c_model,
            rs_model=self.rs_model,
            scal_opp=self.scal_opp,
            scal_ss=self.scal_ss,
            c_ss=self.c_ss,
            c_opp=self.c_opp,
            nlx=self.nlx,
            qac=self.qac
        )

        super().build(input_shape)

    @tf.function(reduce_retracing=True)
    def call(self, inputs: tuple[tf.Tensor, tf.Tensor], **kwargs) -> tf.Tensor:
        """
        Forward pass:
          1) Unpack (LMF_x, LMF_MP2) from NN output.
          2) Compute pointwise e_xc using cached TF function.
          3) Return [e_xc, LMF_x, LMF_MP2].
        """
        nn_output, features = inputs

        # IMPORTANT: keep (batch, 1) shape for the LMFs  → matches dft.make_exc_density_calc
        # Using [:, :1] instead of [:, 0] avoids rank-1 tensors.
        lmf_x   = nn_output[:, :1]   # shape (batch, 1)
        lmf_mp2 = nn_output[:, 1:2]  # shape (batch, 1)

        # Compute e_xc density (batch, 1)
        xc_density = self.exc_density_calc(lmf_x, lmf_mp2, features)

        # Concatenate with the original NN outputs for downstream losses/monitoring
        # Result shape: (batch, 3) = [e_xc, LMF_x, LMF_MP2]
        return tf.concat([xc_density, lmf_x, lmf_mp2], axis=1)

    def compute_output_shape(self, input_shape):
        # Output is always 3 columns per sample
        # Return dynamic batch dimension if unknown
        return (input_shape[0][0], 3)
