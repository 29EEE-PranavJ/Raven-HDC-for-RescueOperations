module raven_encoder (

    input  logic [7:0]   sample,
    output logic [127:0] query_hv

);

    // ------------------------------------------------
    // RAVEN-HDC V1.0 CONFIGURATION
    // ------------------------------------------------

    localparam HV_DIM   = 128;
    localparam INPUT_DIM = 8;

    // ------------------------------------------------
    // ITEM MEMORY
    // ------------------------------------------------

    logic [127:0] item_memory [0:10];

    logic [127:0] terms [0:7];

    integer i;
    integer b;
    integer vote_count;

    // ------------------------------------------------
    // LOAD PYTHON-GENERATED ITEM MEMORY
    // ------------------------------------------------

    initial begin
        $readmemh(
            "vectors/raven_item_memory.hex",
            item_memory
        );
    end

    // ------------------------------------------------
    // BINARY HDC ENCODING
    // ------------------------------------------------

    always_comb begin

        query_hv = '0;

        // STEP 1: BINDING

        for (i = 0; i < INPUT_DIM; i = i + 1) begin

            terms[i] =
                item_memory[i] ^
                item_memory[8 + sample[i]];

        end

        // STEP 2: MAJORITY BUNDLING

        for (b = 0; b < HV_DIM; b = b + 1) begin

            vote_count = 0;

            for (i = 0; i < INPUT_DIM; i = i + 1) begin

                vote_count =
                    vote_count + terms[i][127-b];

            end

            // STEP 3: TIE BREAKING

            if (vote_count > 4)
                query_hv[127-b] = 1'b1;

            else if (vote_count < 4)
                query_hv[127-b] = 1'b0;

            else
                query_hv[127-b] = item_memory[10][127-b];

        end

    end

endmodule