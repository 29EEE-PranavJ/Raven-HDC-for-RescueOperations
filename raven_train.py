
import numpy as np

from raven_encode import (
    raven_generate_item_memory,
    raven_encode_sample
)

# ==========================================
# RAVEN-HDC V1.0 - TRAINING CONFIGURATION
# ==========================================

HV_DIM = 128
INPUT_DIM = 8
NUM_CLASSES = 3
TRAIN_PER_CLASS = 200
TEST_PER_CLASS = 100

RANDOM_SEED = 123

CLASS_NAMES = {
    0: "NORMAL",
    1: "WARNING",
    2: "CRITICAL"
}


# ==========================================
# SYNTHETIC DATASET GENERATION
# ==========================================


def raven_generate_dataset(rng, samples_per_class):

    dataset = []
    labels = []

    active_ranges = {
        0: (0, 2),
        1: (3, 5),
        2: (6, 8)
    }

    for class_id in range(NUM_CLASSES):

        minimum, maximum = active_ranges[class_id]

        for _ in range(samples_per_class):

            active_count = rng.integers(
                minimum,
                maximum + 1
            )

            active_features = rng.choice(
                INPUT_DIM,
                size=active_count,
                replace=False
            )

            sample_value = sum(
                1 << int(i)
                for i in active_features
            )

            dataset.append(sample_value)
            labels.append(class_id)

    return np.array(dataset), np.array(labels)


# ==========================================
# HDC MAJORITY BUNDLING
# ==========================================


def raven_majority_bundle(hypervectors, tie_break):

    vote_sum = np.sum(hypervectors, axis=0)
    total = len(hypervectors)

    prototype = np.where(
        vote_sum > total / 2,
        1,
        np.where(
            vote_sum < total / 2,
            0,
            tie_break
        )
    ).astype(np.uint8)

    return prototype


# ==========================================
# HDC TRAINING
# ==========================================

def raven_train(train_samples, train_labels, item_memory):

    prototypes = np.zeros(
        (NUM_CLASSES, HV_DIM),
        dtype=np.uint8
    )

    for class_id in range(NUM_CLASSES):

        class_samples = train_samples[
            train_labels == class_id
        ]

        encoded_vectors = []

        for sample in class_samples:

            hv = raven_encode_sample(
                int(sample),
                item_memory
            )

            encoded_vectors.append(hv)

        encoded_vectors = np.array(encoded_vectors)

        prototypes[class_id] = raven_majority_bundle(
    encoded_vectors,
    item_memory[10]
)

        print(
            f"Class {class_id}: {CLASS_NAMES[class_id]} "
            f"| Training samples: {len(class_samples)}"
        )

    return prototypes


# ==========================================
# HAMMING DISTANCE CLASSIFIER
# ==========================================

def raven_classify(sample, item_memory, prototypes):

    query = raven_encode_sample(sample, item_memory)

    distances = np.sum(
        query != prototypes,
        axis=1
    )

    predicted_class = int(np.argmin(distances))

    return predicted_class, distances


# ==========================================
# MODEL EVALUATION
# ==========================================

def raven_evaluate(test_samples, test_labels, item_memory, prototypes):

    correct = 0
    confusion = np.zeros(
        (NUM_CLASSES, NUM_CLASSES),
        dtype=np.int32
    )

    for sample, actual_class in zip(test_samples, test_labels):

        predicted_class, _ = raven_classify(
            int(sample),
            item_memory,
            prototypes
        )

        confusion[actual_class, predicted_class] += 1

        if predicted_class == actual_class:
            correct += 1

    accuracy = (correct / len(test_samples)) * 100

    print("\n========== EVALUATION ==========")

    print(f"Testing samples : {len(test_samples)}")
    print(f"Correct         : {correct}")
    print(f"Accuracy        : {accuracy:.2f}%")

    print("\nConfusion Matrix:")
    print("Rows = Actual Class")
    print("Columns = Predicted Class")

    print(confusion)

    return accuracy


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    rng = np.random.default_rng(RANDOM_SEED)

    # Generate ONE shared item memory
    item_memory = raven_generate_item_memory()

    # Independent training and testing datasets
    train_samples, train_labels = raven_generate_dataset(
        rng,
        TRAIN_PER_CLASS
    )

    test_samples, test_labels = raven_generate_dataset(
        rng,
        TEST_PER_CLASS
    )

    print("===================================")
    print("          RAVEN-HDC V1.0")
    print("          HDC TRAINING")
    print("===================================")

    print("\nTraining samples:", len(train_samples))
    print("Testing samples :", len(test_samples))

    # Train three class prototypes
    prototypes = raven_train(
        train_samples,
        train_labels,
        item_memory
    )

    # Evaluate on unseen samples
    accuracy = raven_evaluate(
        test_samples,
        test_labels,
        item_memory,
        prototypes
    )

    print("\n========== MODEL SUMMARY ==========")
    print("Hypervector dimension:", HV_DIM)
    print("Number of classes:", NUM_CLASSES)
    print("Number of prototypes:", len(prototypes))

    for class_id, prototype in enumerate(prototypes):

        hex_value = format(
            int(''.join(str(int(bit)) for bit in prototype), 2),
            '032x'
        )

        print(
            f"\n{CLASS_NAMES[class_id]} Prototype:"
        )
        print(hex_value)

    print("\nRAVEN-HDC TRAINING COMPLETED.")
