
module tb_raven_full;

    localparam NUM_TESTS = 300;

    logic [7:0] sample;

    logic [1:0] predicted_class;
    logic [7:0] minimum_distance;

    logic [7:0] distance_normal;
    logic [7:0] distance_warning;
    logic [7:0] distance_critical;

    logic [7:0] test_samples [0:NUM_TESTS-1];
    logic [33:0] expected [0:NUM_TESTS-1];

    integer passed = 0;
    integer failed = 0;
    integer i;

    raven_top dut (

        .sample(sample),

        .predicted_class(predicted_class),
        .minimum_distance(minimum_distance),

        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical)

    );

    initial begin

        $readmemh(
            "vectors/raven_test_samples.hex",
            test_samples
        );

        $readmemh(
            "vectors/raven_test_expected.hex",
            expected
        );

        $display("======================================");
        $display(" RAVEN-HDC FULL DATASET VERIFICATION");
        $display("======================================");

        for (i = 0; i < NUM_TESTS; i = i + 1) begin

            sample = test_samples[i];

            #1;

            if (
                predicted_class === expected[i][33:32] &&
                minimum_distance === expected[i][31:24] &&
                distance_normal === expected[i][23:16] &&
                distance_warning === expected[i][15:8] &&
                distance_critical === expected[i][7:0]
            ) begin

                passed = passed + 1;

            end else begin

                failed = failed + 1;

                $display(
                    "FAIL Sample %0d | Input=%0d",
                    i,
                    sample
                );

                $display(
                    "Expected: Class=%0d Min=%0d D=%0d,%0d,%0d",
                    expected[i][33:32],
                    expected[i][31:24],
                    expected[i][23:16],
                    expected[i][15:8],
                    expected[i][7:0]
                );

                $display(
                    "Actual:   Class=%0d Min=%0d D=%0d,%0d,%0d",
                    predicted_class,
                    minimum_distance,
                    distance_normal,
                    distance_warning,
                    distance_critical
                );

            end

        end

        $display("--------------------------------------");
        $display("TOTAL TESTS : %0d", NUM_TESTS);
        $display("PASSED      : %0d", passed);
        $display("FAILED      : %0d", failed);

        if (failed == 0)
            $display("RAVEN-HDC: RTL-PYTHON EXACT MATCH");
        else
            $fatal(1, "RTL-PYTHON MISMATCH DETECTED");

        $display("======================================");

        $finish;

    end

endmodule
