# User story: Set thermostat target temperature

As a smart home user
I want to set the target temperature of my thermostat
so that my room has the temperature I want.

## Acceptance criteria
AC1: A logged-in user can set the target temperature of a thermostat between 5 °C and 30 °C.
AC2: Values below 5 °C or above 30 °C are rejected with a clear error message.
AC3: Target temperature can only be set on devices of type thermostat.
AC4: Requests without a valid API token are rejected with HTTP 401.
