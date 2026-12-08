
module raven_top (

    input logic [7:0] sample,

    output logic [1:0] predicted_class,
    output logic [7:0] minimum_distance,

    // Debug outputs for verification
    output logic [7:0] distance_normal,
    output logic [7:0] distance_warning,
    output logic [7:0] distance_critical

);

    logic [127:0] query_hv;

    // -----------------------------------------
    // BLOCK 1: HDC ENCODER
    // -----------------------------------------

    raven_encoder encoder (

        .sample(sample),
        .query_hv(query_hv)

    );

    // -----------------------------------------
    // BLOCK 2: PARALLEL DISTANCE ENGINE
    // -----------------------------------------

    raven_distance_engine distance_engine (

        .query_hv(query_hv),

        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical)

    );

    // -----------------------------------------
    // BLOCK 3: CLASSIFIER
    // -----------------------------------------

    raven_classifier classifier (

        .distance_normal(distance_normal),
        .distance_warning(distance_warning),
        .distance_critical(distance_critical),

        .predicted_class(predicted_class),
        .minimum_distance(minimum_distance)

    );

endmodule
