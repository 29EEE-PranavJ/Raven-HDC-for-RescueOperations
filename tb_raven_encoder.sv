module tb_raven_encoder;

    logic [7:0] sample;
    logic [127:0] query_hv;

    raven_encoder dut (
        .sample(sample),
        .query_hv(query_hv)
    );

    initial begin

        $display("==============================");
        $display(" RAVEN-HDC ENCODER TEST");
        $display("==============================");

        sample = 8'd165;

        #10;

        $display("Input Sample : %0d", sample);
        $display("Input Binary : %08b", sample);
        $display("RTL Output   : %032h", query_hv);

        if (query_hv === 128'h4d553a7adcf6b12d3822b1745e2fef4a) begin

            $display("PASS: PYTHON-RTL MATCH");

        end else begin

            $display("FAIL: PYTHON-RTL MISMATCH");
            $fatal(1);

        end

        $display("==============================");

        $finish;

    end

endmodule