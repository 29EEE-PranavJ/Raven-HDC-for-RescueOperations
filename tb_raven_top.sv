
module tb_raven_top;

    logic [7:0] sample;

    logic [1:0] predicted_class;
    logic [7:0] minimum_distance;

    logic [7:0] distance_normal;
    logic [7:0] distance_warning;
    logic [7:0] distance_critical;

    integer passed = 0;
    integer failed = 0;

    raven_top dut (

        .sample(sample),

        .predicted_class(predicted_class),
        .minimum_distance(minimum_distance),

        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical)

    );

    initial begin

        $display("======================================");
        $display("       RAVEN-HDC TOP-LEVEL TEST");
        $display("======================================");

        sample = 8'd165;

        #10;

        $display("Input Sample       : %0d", sample);

        $display("NORMAL Distance    : %0d", distance_normal);
        $display("WARNING Distance   : %0d", distance_warning);
        $display("CRITICAL Distance  : %0d", distance_critical);

        $display("--------------------------------------");

        $display("Predicted Class    : %0d", predicted_class);
        $display("Minimum Distance   : %0d", minimum_distance);

        // Verify the entire pipeline
        if (
            distance_normal == 27 &&
            distance_warning == 28 &&
            distance_critical == 30 &&
            predicted_class == 0 &&
            minimum_distance == 27
        ) begin

            $display("PASS: COMPLETE RAVEN PIPELINE");
            passed = passed + 1;

        end else begin

            $display("FAIL: PIPELINE MISMATCH");
            failed = failed + 1;

        end

        $display("--------------------------------------");
        $display("PASSED: %0d", passed);
        $display("FAILED: %0d", failed);

        if (failed == 0)
            $display("RAVEN-HDC TOP-LEVEL: PASSED");
        else
            $fatal(1, "TOP-LEVEL VERIFICATION FAILED");

        $display("======================================");

        $finish;

    end

endmodule
