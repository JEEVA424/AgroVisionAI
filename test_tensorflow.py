
import tensorflow as tf
import numpy as np
import sys

print("=" * 45)
print("AGROVISION AI - TENSORFLOW TEST")
print("=" * 45)

print("Python version:", sys.version)
print("TensorFlow version:", tf.__version__)
print("NumPy version:", np.__version__)

# Test TensorFlow calculation
a = tf.constant([[1, 2], [3, 4]])
b = tf.constant([[5, 6], [7, 8]])

result = tf.matmul(a, b)

print("\nTensorFlow calculation:")
print(result.numpy())

# Check available devices
print("\nAvailable devices:")
print(tf.config.list_physical_devices())

print("\nTENSORFLOW INSTALLED SUCCESSFULLY!")
print("=" * 45)
