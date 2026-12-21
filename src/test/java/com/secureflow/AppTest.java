package com.secureflow;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class AppTest {

    @Test
    void statusReturnsOk() {
        App app = new App();
        assertEquals("secureflow-ok", app.status());
    }
}
