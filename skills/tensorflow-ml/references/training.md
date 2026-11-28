# Training and input pipelines

## TFRecord classifier

This pipeline expects JPEG bytes in an `image` field and a zero-based integer class ID in `label`. Images remain in the 0–255 range until the model's rescaling layer. Preserve the class mapping alongside the model.

```python
import tensorflow as tf
from tensorflow import keras


def make_dataset(file_pattern, *, training, batch_size=32):
    files = sorted(tf.io.gfile.glob(file_pattern))
    if not files:
        raise ValueError(f"No TFRecord inputs matched {file_pattern}")

    def decode(record):
        fields = tf.io.parse_single_example(
            record,
            {
                "image": tf.io.FixedLenFeature([], tf.string),
                "label": tf.io.FixedLenFeature([], tf.int64),
            },
        )
        image = tf.io.decode_jpeg(fields["image"], channels=3)
        return tf.image.resize(image, (224, 224)), fields["label"]

    dataset = tf.data.TFRecordDataset(files, num_parallel_reads=tf.data.AUTOTUNE)
    if training:
        dataset = dataset.shuffle(4096, reshuffle_each_iteration=True)
    dataset = dataset.map(decode, num_parallel_calls=tf.data.AUTOTUNE)
    return dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)


def make_model(num_classes):
    return keras.Sequential([
        keras.Input((224, 224, 3)),
        keras.layers.Rescaling(1 / 255),
        keras.layers.Conv2D(32, 3, strides=2, activation="relu"),
        keras.layers.GlobalAveragePooling2D(),
        keras.layers.Dense(num_classes, dtype="float32"),
    ])


model = make_model(num_classes=10)
model.compile(
    optimizer=keras.optimizers.Adam(),
    loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True),
    metrics=[keras.metrics.SparseCategoricalAccuracy()],
)
model.fit(
    make_dataset("data/train-*.tfrecord", training=True),
    validation_data=make_dataset("data/val-*.tfrecord", training=False),
    epochs=20,
    callbacks=[
        keras.callbacks.ModelCheckpoint(
            "best.keras", monitor="val_loss", mode="min", save_best_only=True
        )
    ],
)
best = keras.models.load_model("best.keras")
```

Give checkpoints separate experiment paths. For a weights-only checkpoint, use the suffix `.weights.h5` and recreate the matching architecture. Manage training interruption recovery separately if you need the exact epoch or input-stream position.

## Fine-tune a pretrained base

1. Match the base's documented preprocessing and input range. For MobileNetV2, its preprocessing expects pixel values in the 0–255 range and scales them to −1 to 1. Skip the classifier example's rescaling when using this preprocessing.
2. Freeze the base with `base.trainable = False`. In the Functional graph, call `base(x, training=False)` to keep BatchNormalization statistics fixed. Compile and actually fit the new head before unfreezing.
3. Unfreeze the intended layers, keep the base call in inference mode for BatchNormalization statistics, and recompile with a smaller learning rate. If normalization scale and offset should also remain fixed, mark the corresponding BatchNormalization layers non-trainable.
4. Compare fine-tuning against the frozen-base checkpoint using the same validation split and preprocessing.

- [Transfer learning and fine-tuning](https://keras.io/guides/transfer_learning/)
- [tf.data performance](https://www.tensorflow.org/guide/data_performance)
