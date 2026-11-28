# Saving and deployment

| Goal | Keras 3 with the TensorFlow backend |
| --- | --- |
| Restore a Keras model | `model.save("model.keras")` and `keras.models.load_model("model.keras")` |
| Export TensorFlow serving endpoints | `model.export("export", format="tf_saved_model")` |
| Invoke an existing SavedModel | Load via `tf.saved_model.load` and inspect the exported signatures |
| Wrap a SavedModel endpoint as a layer | Use `keras.layers.TFSMLayer` with the artifact's actual endpoint name |

Register custom objects with `keras.saving.register_keras_serializable` and provide serialization config when needed. Import the module defining those objects before loading a Keras archive. Keep safe deserialization enabled, and load model artifacts only from trusted sources. A serving artifact exposes traced endpoints and does not restore the original Keras architecture or training state.

## Convert a SavedModel to an edge artifact

```python
from pathlib import Path

import tensorflow as tf

converter = tf.lite.TFLiteConverter.from_saved_model("export")
converter.optimizations = [tf.lite.Optimize.DEFAULT]
Path("model.tflite").write_bytes(converter.convert())
```

For integer-only deployment, supply a representative dataset with the same input preprocessing, shape, and dtypes as the model expects during calibration. Set the supported op set and I/O types for the target. A default optimization setting alone does not guarantee integer-only operators or integer I/O. Validate output parity, size and latency with the deployment's actual LiteRT runtime and delegate.

- [Keras 3 migration](https://keras.io/guides/migrating_to_keras_3/)
- [Keras inference export](https://keras.io/api/models/model_saving_apis/export/)
