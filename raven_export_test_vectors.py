
import sys
import numpy as np

sys.path.insert(0, "python")

from raven_encode import raven_generate_item_memory
from raven_train import (
    TRAIN_PER_CLASS,
    TEST_PER_CLASS,
    raven_generate_dataset,
    raven_train,
    raven_classify
)

ITEM_MEMORY_SEED = 42
DATASET_SEED = 123

SAMPLE_FILE = "vectors/raven_test_samples.hex"
EXPECTED_FILE = "vectors/raven_test_expected.hex"


def raven_export_test_vectors():

    # Reproduce the exact Python training sequence
    rng = np.random.default_rng(DATASET_SEED)

    item_memory = raven_generate_item_memory(
        seed=ITEM_MEMORY_SEED
    )

    train_samples, train_labels = raven_generate_dataset(
        rng,
        TRAIN_PER_CLASS
    )

    test_samples, test_labels = raven_generate_dataset(
        rng,
        TEST_PER_CLASS
    )

    prototypes = raven_train(
        train_samples,
        train_labels,
        item_memory
    )

    with open(SAMPLE_FILE, "w") as sample_file, \
         open(EXPECTED_FILE, "w") as expected_file:

        correct = 0

        for sample, actual_label in zip(test_samples, test_labels):

            predicted_class, distances = raven_classify(
                sample,
                item_memory,
                prototypes
            )

            minimum_distance = int(np.min(distances))

            # Pack:
            # [33:32] predicted class
            # [31:24] minimum distance
            # [23:16] NORMAL distance
            # [15:8]  WARNING distance
            # [7:0]   CRITICAL distance

            packed = (
                (int(predicted_class) << 32)
                | (minimum_distance << 24)
                | (int(distances[0]) << 16)
                | (int(distances[1]) << 8)
                | int(distances[2])
            )

            sample_file.write(f"{int(sample):02x}\n")
            expected_file.write(f"{packed:09x}\n")

            if predicted_class == actual_label:
                correct += 1

    print("====================================")
    print(" RAVEN-HDC TEST VECTOR EXPORT")
    print("====================================")
    print("Test samples :", len(test_samples))
    print("Correct      :", correct)
    print("Accuracy     :", f"{100 * correct / len(test_samples):.2f}%")
    print("Samples file :", SAMPLE_FILE)
    print("Expected file:", EXPECTED_FILE)
    print("====================================")


if __name__ == "__main__":
    raven_export_test_vectors()
