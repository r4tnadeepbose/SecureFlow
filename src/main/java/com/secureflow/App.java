package com.secureflow;

/**
 * Minimal Java component used to demonstrate Maven build lifecycle
 * (validate/compile/test/package/install) in the SecureFlow pipeline.
 * The primary application services are Python (FastAPI) and React.
 */
public class App {

    public String status() {
        return "secureflow-ok";
    }

    public static void main(String[] args) {
        System.out.println(new App().status());
    }
}
