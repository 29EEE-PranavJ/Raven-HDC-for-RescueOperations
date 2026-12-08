module raven_distance_engine (

    input  logic [127:0] query_hv,

    output logic [7:0] distance_normal,
    output logic [7:0] distance_warning,
    output logic [7:0] distance_critical

);

    logic [127:0] prototypes [0:2];

    logic [127:0] xor_normal;
    logic [127:0] xor_warning;
    logic [127:0] xor_critical;

    initial begin
        $readmemh(
            "vectors/raven_class_prototypes.hex",
            prototypes
        );
    end

    always_comb begin
        xor_normal   = query_hv ^ prototypes[0];
        xor_warning  = query_hv ^ prototypes[1];
        xor_critical = query_hv ^ prototypes[2];
    end

    function automatic [7:0] raven_popcount(
        input logic [127:0] value
    );

        integer i;

        begin
            raven_popcount = 0;

            for (i = 0; i < 128; i = i + 1)
                raven_popcount = raven_popcount + value[i];
        end

    endfunction

    always_comb begin
        distance_normal   = raven_popcount(xor_normal);
        distance_warning  = raven_popcount(xor_warning);
        distance_critical = raven_popcount(xor_critical);
    end

endmodule