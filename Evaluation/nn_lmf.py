# nn_lmf.py  ───────────────────────────────────────────────────────────
# Defines:
#   1) A simple feed-forward neural network that outputs local mixing functions
#      (LMFs) for exchange and MP2 terms: [f_x, f_mp2].
#   2) A loader to read TurboMole-style flattened weight files and inject them
#      back into the Keras model.

import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import Input, Dense
from tensorflow.keras.models import Model


def build(hidden=128, layers=4):
    """
    Build a simple fully-connected NN for local mixing functions.

    Parameters
    ----------
    hidden : int
        Number of hidden units per Dense layer (default=128).
    layers : int
        Total number of layers (including output) (default=4).

    Returns
    -------
    model : keras.Model
        A Keras model mapping 7 input features → 2 outputs [f_x, f_mp2].
    """
    xin = Input(shape=(7,))         # Input: 7 features per grid point
    x   = xin

    # Hidden stack (layers-1 Dense layers with GELU activation)
    for _ in range(layers - 1):
        x = Dense(hidden, activation='gelu', dtype='float32')(x)

    # Final output layer: 2 outputs with sigmoid activation
    # f_x   = local mixing function for exact exchange
    # f_mp2 = local mixing function for MP2 correlation
    x = Dense(2, activation='sigmoid', dtype='float32')(x)

    return Model(xin, x, name="NN_LMF")


def load_turbomole(model, base, suffix='800'):
    """
    Load NN weights saved in TurboMole flat format and insert them into a Keras model.

    Parameters
    ----------
    model : keras.Model
        Model created with `build()`, must have same architecture.
    base : str
        Base path (without suffix) for weights.
    suffix : str
        Suffix identifying which epoch's weights to load (default='800').

    Notes
    -----
    - Reads two files: {base}_exx_{suffix} and {base}_mp2_{suffix}
    - Assigns hidden layers entirely from EXX weights (duplicated)
    - Splits the final output layer: col-0 from EXX, col-1 from MP2
    """
    # Load EXX and MP2 weights as flattened arrays
    flat_exx = np.loadtxt(f'{base}_exx_{suffix}')
    flat_mp2 = np.loadtxt(f'{base}_mp2_{suffix}')

    layers = model.layers[1:]  # skip Input layer
    pos = 0

    # Hidden layers: load EXX weights only (shared for both heads)
    for layer in layers[:-1]:
        W, b = layer.get_weights()
        wsize, bsize = W.size, b.size

        # Fill weights and biases from flattened EXX array
        W[:] = flat_exx[pos : pos + wsize].reshape(W.shape)
        b[:] = flat_exx[pos + wsize : pos + wsize + bsize]
        layer.set_weights([W, b])

        pos += wsize + bsize

    # Final output layer: EXX fills column 0, MP2 fills column 1
    W, b = layers[-1].get_weights()
    wsize, bsize = W.shape[0] * 2, 2  # 128×2 weights + 2 biases

    # Extract from flat arrays
    W_exx = flat_exx[pos : pos + W.shape[0]].reshape(-1)
    b_exx = flat_exx[pos + W.shape[0] : pos + W.shape[0] + 1]

    W_mp2 = flat_mp2[pos : pos + W.shape[0]].reshape(-1)
    b_mp2 = flat_mp2[pos + W.shape[0] : pos + W.shape[0] + 1]

    # Assign into columns
    W[:, 0] = W_exx
    W[:, 1] = W_mp2
    b[:] = [b_exx[0], b_mp2[0]]

    layers[-1].set_weights([W, b])
