
module tb_raven_classifier;

    logic [7:0] distance_normal;
    logic [7:0] distance_warning;
    logic [7:0] distance_critical;

    logic [1:0] predicted_class;
    logic [7:0] minimum_distance;

    integer passed = 0;
    integer failed = 0;

    raven_classifier dut (

        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical),

        .predicted_class(predicted_class),
        .minimum_distance(minimum_distance)

    );

    task automatic check_case(
        input [7:0] dn,
        input [7:0] dw,
        input [7:0] dc,
        input [1:0] expected_class,
        input [7:0] expected_distance,
        input integer test_number
    );

        begin

            distance_normal   = dn;
            distance_warning  = dw;
            distance_critical = dc;

            #1;

            if (
                predicted_class === expected_class &&
                minimum_distance === expected_distance
            ) begin

                $display(
                    "PASS Test %0d | Class=%0d | Distance=%0d",
                    test_number,
                    predicted_class,
                    minimum_distance
                );

                passed = passed + 1;

            end else begin

                $display(
                    "FAIL Test %0d | Expected Class=%0d Distance=%0d | Got Class=%0d Distance=%0d",
                    test_number,
                    expected_class,
                    expected_distance,
                    predicted_class,
                    minimum_distance
                );

                failed = failed + 1;

            end

        end

    endtask

    initial begin

        $display("======================================");
        $display(" RAVEN-HDC CLASSIFIER VERIFICATION");
        $display("======================================");

        // Test 1: NORMAL wins
        check_case(27, 28, 30, 0, 27, 1);

        // Test 2: WARNING wins
        check_case(35, 12, 29, 1, 12, 2);

        // Test 3: CRITICAL wins
        check_case(40, 25, 8, 2, 8, 3);

        // Test 4: NORMAL and WARNING tie
        check_case(10, 10, 20, 0, 10, 4);

        // Test 5: WARNING and CRITICAL tie
        check_case(20, 10, 10, 1, 10, 5);

        // Test 6: All three tie
        check_case(15, 15, 15, 0, 15, 6);

        // Test 7: Zero distance
        check_case(0, 12, 25, 0, 0, 7);

        // Test 8: Maximum possible distance
        check_case(255, 128, 127, 2, 127, 8);

        $display("--------------------------------------");

        $display("PASSED: %0d", passed);
        $display("FAILED: %0d", failed);

        if (failed == 0)
            $display("RAVEN CLASSIFIER: ALL TESTS PASSED");
        else
            $fatal(1, "RAVEN CLASSIFIER VERIFICATION FAILED");

        $display("======================================");

        $finish;

    end

endmodule
