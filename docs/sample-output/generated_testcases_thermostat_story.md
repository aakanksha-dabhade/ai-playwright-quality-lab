# AI-generated test cases – thermostat_story

LLM provider: `mock`  
Quality gate: **PASSED**

## Test cases (to be reviewed by a test engineer)

| ID | Title | Type | Priority | Covers |
|---|---|---|---|---|
| TC-01 | Verify: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C. | positive | high | AC1 |
| TC-02 | Negative: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C. with invalid input | negative | medium | AC1 |
| TC-03 | Verify: Values below 5 °C or above 30 °C are rejected with a clear error message. | positive | high | AC2 |
| TC-04 | Negative: Values below 5 °C or above 30 °C are rejected with a clear error message. with invalid input | negative | medium | AC2 |
| TC-05 | Verify: Target temperature can only be set on devices of type thermostat. | positive | high | AC3 |
| TC-06 | Negative: Target temperature can only be set on devices of type thermostat. with invalid input | negative | medium | AC3 |
| TC-07 | Verify: Requests without a valid API token are rejected with HTTP 401. | positive | high | AC4 |
| TC-08 | Negative: Requests without a valid API token are rejected with HTTP 401. with invalid input | negative | medium | AC4 |

### TC-01 – Verify: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C.
1. Prepare preconditions for AC1
2. Perform: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C.
**Expected:** A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C.

### TC-02 – Negative: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C. with invalid input
1. Perform AC1 with invalid or missing data
**Expected:** The system rejects the input with a clear error and no data is changed

### TC-03 – Verify: Values below 5 °C or above 30 °C are rejected with a clear error message.
1. Prepare preconditions for AC2
2. Perform: Values below 5 °C or above 30 °C are rejected with a clear error message.
**Expected:** Values below 5 °C or above 30 °C are rejected with a clear error message.

### TC-04 – Negative: Values below 5 °C or above 30 °C are rejected with a clear error message. with invalid input
1. Perform AC2 with invalid or missing data
**Expected:** The system rejects the input with a clear error and no data is changed

### TC-05 – Verify: Target temperature can only be set on devices of type thermostat.
1. Prepare preconditions for AC3
2. Perform: Target temperature can only be set on devices of type thermostat.
**Expected:** Target temperature can only be set on devices of type thermostat.

### TC-06 – Negative: Target temperature can only be set on devices of type thermostat. with invalid input
1. Perform AC3 with invalid or missing data
**Expected:** The system rejects the input with a clear error and no data is changed

### TC-07 – Verify: Requests without a valid API token are rejected with HTTP 401.
1. Prepare preconditions for AC4
2. Perform: Requests without a valid API token are rejected with HTTP 401.
**Expected:** Requests without a valid API token are rejected with HTTP 401.

### TC-08 – Negative: Requests without a valid API token are rejected with HTTP 401. with invalid input
1. Perform AC4 with invalid or missing data
**Expected:** The system rejects the input with a clear error and no data is changed
