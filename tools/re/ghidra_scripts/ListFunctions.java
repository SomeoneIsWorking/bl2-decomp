// Writes every function of the program that has a body: `<entry> <body bytes>`, hexadecimal and decimal.
// Args: <output file>. tools/progress.py counts the README's Progress section over these lists.
//@category BL2
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;

import java.io.PrintWriter;

public class ListFunctions extends GhidraScript {
    @Override
    protected void run() throws Exception {
        try (PrintWriter out = new PrintWriter(getScriptArgs()[0], "UTF-8")) {
            for (Function function : currentProgram.getFunctionManager().getFunctions(true)) {
                out.printf("0x%08x %d%n", function.getEntryPoint().getOffset(), function.getBody().getNumAddresses());
            }
        }
    }
}
