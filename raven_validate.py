
import numpy as np

from raven_encode import raven_generate_item_memory

from raven_train import (
    NUM_CLASSES,
    TRAIN_PER_CLASS,
    TEST_PER_CLASS,
    raven_generate_dataset,
    raven_train,
    raven_classify
)


if __name__ == "__main__":

    # Fixed dataset across all experiments
    rng = np.random.default_rng(123)

    train_samples, train_labels = raven_generate_dataset(
        rng, TRAIN_PER_CLASS
    )

    test_samples, test_labels = raven_generate_dataset(
        rng, TEST_PER_CLASS
    )

    results = []

    print("===================================")
    print("       RAVEN-HDC VALIDATION")
    print("===================================")

    # Test ten different item memories
    for seed in range(10, 20):

        item_memory = raven_generate_item_memory(seed)

        prototypes = raven_train(
            train_samples,
            train_labels,
            item_memory
        )

        correct = 0

        for sample, actual in zip(test_samples, test_labels):

            predicted, distances = raven_classify(
                int(sample),
                item_memory,
                prototypes
            )

            if predicted == actual:
                correct += 1

        accuracy = 100.0 * correct / len(test_samples)

        results.append(accuracy)

        print(
            f"Item Memory Seed {seed}: "
            f"{accuracy:.2f}%"
        )

    results = np.array(results)

    print("\n========== VALIDATION SUMMARY ==========")

    print(f"Experiments : {len(results)}")
    print(f"Minimum     : {results.min():.2f}%")
    print(f"Maximum     : {results.max():.2f}%")
    print(f"Mean        : {results.mean():.2f}%")
    print(f"Std Dev     : {results.std():.2f}%")

    print("\nRAVEN-HDC VALIDATION COMPLETED.")
