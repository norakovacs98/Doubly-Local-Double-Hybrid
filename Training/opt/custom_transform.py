#!/usr/bin/env python
# transforms.py
#
# Simple preprocessing layers for input features in the Local Double Hybrid NN pipeline.
#
# Provides:
#   • SignedLogTransform :  log(1 + |x|) * sign(x)
#   • AbsLogTransform    :  log(1 + |x|)
#   • NoneTransform      :  identity (no transform)
#
# Notes
# -----
# • These are stateless tf.keras.layers.Layer subclasses, usable as
#   "preprocessing" layers in a tf.keras.Model.
# • A small epsilon (1e-16) is added inside the log to avoid NaNs
#   when inputs are exactly zero.
#
# Maintainer: Nora Kovacs <kovacs@tu-berlin.de>

import tensorflow as tf


class SignedLogTransform(tf.keras.layers.Layer):
    """
    Apply a signed log transform:
        y = sign(x) * log(1 + |x|)
    """

    def call(self, inputs: tf.Tensor) -> tf.Tensor:
        eps = tf.constant(1e-16, dtype=inputs.dtype)   # avoid log(0)
        return tf.sign(inputs) * tf.math.log(tf.abs(inputs) + 1.0 + eps)


class AbsLogTransform(tf.keras.layers.Layer):
    """
    Apply an absolute log transform:
        y = log(1 + |x|)
    """

    def call(self, inputs: tf.Tensor) -> tf.Tensor:
        eps = tf.constant(1e-16, dtype=inputs.dtype)   # avoid log(0)
        return tf.math.log(tf.math.abs(inputs) + 1.0 + eps)


class NoneTransform(tf.keras.layers.Layer):
    """
    Identity transform (no-op).
    Useful placeholder when no preprocessing is desired.
    """

    def call(self, inputs: tf.Tensor) -> tf.Tensor:
        return inputs


