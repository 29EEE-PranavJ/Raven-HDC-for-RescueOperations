
import numpy as np
import argparse

HV_DIM = 128
INPUT_DIM = 8
ITEM_MEMORY_SIZE = 11
RANDOM_SEED = 42


def raven_generate_item_memory(seed=RANDOM_SEED):
    rng = np.random.default_rng(seed)

    # 8 feature IDs + 2 value vectors + 1 tie-break vector
    return rng.integers(
        0, 2,
        size=(ITEM_MEMORY_SIZE, HV_DIM),
        dtype=np.uint8
    )


def raven_encode_sample(sample, item_memory):

    if not isinstance(sample, (int, np.integer)):
        raise TypeError("Sample must be an integer.")

    if not 0 <= sample < (1 << INPUT_DIM):
        raise ValueError("Sample must fit within 8 bits.")

    if item_memory.shape != (ITEM_MEMORY_SIZE, HV_DIM):
        raise ValueError("Invalid Item Memory dimensions.")

    # Generate eight bound feature-value hypervectors
    terms = np.zeros((INPUT_DIM, HV_DIM), dtype=np.uint8)

    for i in range(INPUT_DIM):

        feature_bit = (sample >> i) & 1

        feature_id = item_memory[i]
        feature_value = item_memory[8 + feature_bit]

        # Binary HDC binding
        terms[i] = feature_id ^ feature_value

    # Binary HDC bundling
    vote_sum = np.sum(terms, axis=0)

    # Fixed random tie-breaking vector
    tie_break = item_memory[10]

    query_hv = np.where(
        vote_sum > INPUT_DIM / 2,
        1,
        np.where(
            vote_sum < INPUT_DIM / 2,
            0,
            tie_break
        )
    ).astype(np.uint8)

    return query_hv


def raven_display_hypervector(hv):

    binary_string = ''.join(str(int(bit)) for bit in hv)
    hex_value = format(int(binary_string, 2), '032x')

    print("\nQuery Hypervector:")
    print(binary_string)

    print("\n128-bit HEX representation:")
    print(hex_value)

    print("\nHypervector dimensions:", len(hv))


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="RAVEN-HDC V1.0 Encoder"
    )

    parser.add_argument(
        "--sample",
        type=int,
        default=165
    )

    args = parser.parse_args()

    item_memory = raven_generate_item_memory()
    query = raven_encode_sample(args.sample, item_memory)

    print("===================================")
    print("          RAVEN-HDC V1.0")
    print("       RECORD-BASED ENCODER")
    print("===================================")

    print("\nInput Sample:", args.sample)
    print("Binary Input:", format(args.sample, '08b'))

    raven_display_hypervector(query)

    assert query.shape == (HV_DIM,)
    assert np.all((query == 0) | (query == 1))

    print("\nEncoder Verification: PASSED")
