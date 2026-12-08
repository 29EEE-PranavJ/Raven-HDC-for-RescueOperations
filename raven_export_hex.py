
import numpy as np

from raven_encode import raven_generate_item_memory
from raven_train import (
    TRAIN_PER_CLASS,
    raven_generate_dataset,
    raven_train
)

# ==========================================
# RAVEN-HDC V1.0 HEX EXPORT
# ==========================================

DATASET_SEED = 123
ITEM_MEMORY_SEED = 42

HV_DIM = 128
INPUT_DIM = 8

ITEM_MEMORY_FILE = "vectors/raven_item_memory.hex"
PROTOTYPE_FILE = "vectors/raven_class_prototypes.hex"


def raven_hv_to_hex(hv):

    if len(hv) != HV_DIM:
        raise ValueError("Invalid hypervector dimension.")

    if not np.all((hv == 0) | (hv == 1)):
        raise ValueError("Hypervector must contain only binary values.")

    binary_string = ''.join(str(int(bit)) for bit in hv)

    return format(int(binary_string, 2), '032x')


def raven_export_vectors(filename, vectors):

    with open(filename, "w") as file:

        for hv in vectors:
            file.write(raven_hv_to_hex(hv) + "\n")

    print(f"Exported: {filename}")
    print(f"Vectors: {len(vectors)}")


def raven_verify_hex(filename, expected_vectors):

    with open(filename, "r") as file:
        lines = [line.strip() for line in file if line.strip()]

    assert len(lines) == expected_vectors

    for line in lines:
        assert len(line) == 32
        int(line, 16)

    print(f"Verification PASSED: {filename}")


if __name__ == "__main__":

    print("===================================")
    print("       RAVEN-HDC V1.0")
    print("          HEX EXPORT")
    print("===================================")

    # Recreate exact item memory used in initial training
    item_memory = raven_generate_item_memory(
        seed=ITEM_MEMORY_SEED
    )

    # Recreate exact training dataset
    rng = np.random.default_rng(DATASET_SEED)

    train_samples, train_labels = raven_generate_dataset(
        rng,
        TRAIN_PER_CLASS
    )

    # Recreate exact trained prototypes
    prototypes = raven_train(
        train_samples,
        train_labels,
        item_memory
    )

    # Export vectors
    raven_export_vectors(
        ITEM_MEMORY_FILE,
        item_memory
    )

    raven_export_vectors(
        PROTOTYPE_FILE,
        prototypes
    )

    # Verify files
    raven_verify_hex(
        ITEM_MEMORY_FILE,
        11
    )

    raven_verify_hex(
        PROTOTYPE_FILE,
        3
    )

    print("\nRAVEN-HDC HEX EXPORT COMPLETED.")
