import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_list_devices(api):
    response = api.get("/api/devices")
    assert response.status == 200
    devices = response.json()
    assert {d["type"] for d in devices} == {"light", "plug", "thermostat"}
    for d in devices:
        assert {"id", "name", "type", "room", "on"} <= d.keys()


@pytest.mark.api
@pytest.mark.parametrize("value", [5, 21, 30])
def test_set_thermostat_within_range(api, value):
    response = api.patch("/api/devices/3", data={"target_c": value})
    assert response.status == 200
    assert response.json()["target_c"] == value


@pytest.mark.api
@pytest.mark.parametrize("value", [4, 4.9, 30.1, 31, "warm"])
def test_reject_thermostat_out_of_range(api, value):
    """Boundary value analysis around 5 and 30 °C (AC2)."""
    response = api.patch("/api/devices/3", data={"target_c": value})
    assert response.status == 400
    assert "between 5 and 30" in response.json()["error"]


@pytest.mark.api
def test_target_temperature_only_for_thermostats(api):
    response = api.patch("/api/devices/1", data={"target_c": 20})
    assert response.status == 400


@pytest.mark.api
def test_unknown_device_returns_404(api):
    assert api.get("/api/devices/999").status == 404


@pytest.mark.api
def test_on_must_be_boolean(api):
    assert api.patch("/api/devices/1", data={"on": "yes"}).status == 400
