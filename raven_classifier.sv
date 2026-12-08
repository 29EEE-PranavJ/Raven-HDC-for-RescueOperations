
module raven_classifier (

    input logic [7:0] distance_normal,
    input logic [7:0] distance_warning,
    input logic [7:0] distance_critical,

    output logic [1:0] predicted_class,
    output logic [7:0] minimum_distance

);

    always_comb begin

        // Initially assume NORMAL is the closest class
        predicted_class = 2'd0;
        minimum_distance = distance_normal;

        // Check WARNING
        if (distance_warning < minimum_distance) begin

            predicted_class = 2'd1;
            minimum_distance = distance_warning;

        end

        // Check CRITICAL
        if (distance_critical < minimum_distance) begin

            predicted_class = 2'd2;
            minimum_distance = distance_critical;

        end

    end

endmodule
