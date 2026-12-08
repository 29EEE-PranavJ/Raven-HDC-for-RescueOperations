`timescale 1ns/1ps

module tb_raven_wave;

    logic [7:0] sample;

    wire [1:0] predicted_class;
    wire [7:0] minimum_distance;
    wire [7:0] distance_normal;
    wire [7:0] distance_warning;
    wire [7:0] distance_critical;

    raven_top dut (
        .sample(sample),
        .predicted_class(predicted_class),
        .minimum_distance(minimum_distance),
        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical)
    );

    initial begin
        $dumpfile("raven_wave.vcd");
        $dumpvars(0, tb_raven_wave);

        sample = 8'd0;
        #10;

        sample = 8'd85;
        #10;

        sample = 8'd165;
        #10;

        sample = 8'd255;
        #10;

        $finish;
    end

endmodule
