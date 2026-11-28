---
name: tensorflow-ml
description: Train, evaluate, and export TensorFlow models with Keras and tf.data. Use when implementing training or input pipelines, fine-tuning a pretrained model, diagnosing device performance, or preparing a model for serving or edge inference.
---

# TensorFlow and Keras

## Establish the model contract

- Check the pinned TensorFlow and Keras versions, configured backend, Python, and runtime device. The examples use Keras 3 with the TensorFlow backend. Keep imports consistent and check legacy projects for `tf_keras` before migrating.
- Define input shapes, dtypes, normalization, label encoding, output meaning, and loss together. Use Sequential for a linear stack and the Functional API for branching, shared layers, or multiple inputs or outputs. In a Keras 3 Functional graph, use Keras layers or `keras.ops` on symbolic inputs.
- For integer class IDs and raw multiclass logits, use `keras.losses.SparseCategoricalCrossentropy(from_logits=True)`. For probabilities, use a matching probability-based loss. Configure metrics for the task, including class-level or threshold-based metrics when aggregates mask rare classes.
- Start with `compile` and `fit`. Override `train_step` or use a custom loop only when the training algorithm needs it. In a custom mixed-float16 loop, account for loss scaling.

## Build and audit the pipeline

- Split at the unit that must generalize, such as patient, device, or time window. Keep duplicates and related examples together. Fit learned preprocessing on training data only. Tune on validation and reserve the held-out test set for final evaluation.
- Use arrays for data that fits in memory. For large or streaming data, use `tf.data` with parallel map and prefetch where profiling supports it. Shuffle training data and apply only label-preserving augmentation. Keep validation and inference preprocessing consistent.
- If caching, place the cache after deterministic preprocessing when it fits and before stochastic augmentation. Shuffle after caching if each epoch should see a fresh order. Check cardinality and pass explicit step counts when using repeating datasets.
- Inspect a batch before training and overfit a tiny subset to check that labels, loss, inputs, and model outputs agree. Choose the checkpoint monitor and direction to match the selection objective. Use early stopping or a learning-rate scheduler when the experiment calls for it.

See [Training and input pipelines](references/training.md) for a TFRecord pipeline, a matching classifier, and two-stage fine-tuning.

## Verify acceleration before tuning it

```sh
python -c "import tensorflow as tf; print(tf.__version__, tf.config.list_physical_devices('GPU'))"
tensorboard --logdir logs/fit --host 127.0.0.1
```

- Confirm your platform's supported device installation using the [TensorFlow install guide](https://www.tensorflow.org/install/pip). Set memory growth, if needed and supported, before device initialization.
- Profile a representative run to distinguish input starvation from device bottlenecks. Try mixed precision on supported hardware, set the policy before building layers, and compare both throughput and evaluation metrics. Keep numerically sensitive output activations or logits in float32 when needed.
- With a distribution strategy, build and compile the model inside its scope and verify the global batch size and input sharding. Compare metrics against the single-device baseline.

## Save and test what you deploy

Use a `.keras` archive for reloading a Keras model and a serving export for TensorFlow SavedModel. For edge deployment, check the target runtime's supported operators, quantization, input shape, and dtypes. Run representative inputs through the exact exported artifact and compare outputs with the original model.

See [Saving and deployment](references/export.md) for current Keras and TensorFlow conversion APIs.
