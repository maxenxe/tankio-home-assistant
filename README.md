# Tankio for Home Assistant

[![Tankio](custom_components/tankio/brand/icon.png)](https://tankio.be/)

See how much rainwater is left in your tank and when it was last measured. This custom integration uses the [Tankio](https://tankio.be/) cloud API to read the tanks you select. It requires a Tankio sensor, an account with at least one configured tank, internet access and **Home Assistant 2026.1 or later**.

[English guide](https://tankio.be/en/blog/home-assistant-water-tank-level-sensor.html) · [Guide en français](https://tankio.be/blog/capteur-citerne-home-assistant.html) · [Nederlands](https://tankio.be/nl/blog/regenwatertank-niveausensor-home-assistant.html) · [Deutsch](https://tankio.be/de/blog/zisterne-fuellstandssensor-home-assistant.html)

## Install

### Install with HACS (recommended)

Tankio is listed in the [HACS](https://www.hacs.xyz/) default catalog. If you already have HACS, you can install Tankio directly.

[![Open Tankio in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=maxenxe&repository=tankio-home-assistant&category=integration)

1. Open **HACS** in Home Assistant and search for **Tankio**, or use the button above.
2. Select **Tankio** and click **Download**.
3. Restart Home Assistant, then [connect your tanks](#connect-your-tanks).

HACS also lets you install future updates.

### Manual installation

1. Download and extract this repository.
2. Copy the entire [custom_components/tankio](custom_components/tankio) folder to `/config/custom_components/tankio`. Check that `manifest.json` is directly inside that folder.
3. Restart Home Assistant. If you already have the manual Tankio integration, replace its folder before restarting and keep your existing configuration.

## Connect your tanks

1. In the [Tankio app](https://app.tankio.be/), verify that your tank has a reading. Open **Settings → Integrations → Home Assistant**.
2. Create a private, read-only API key, select the tanks to share and copy the key while it is displayed.
3. In Home Assistant, open **Settings → Devices & services → Add integration → Tankio** and paste the key.

[![Add Tankio to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tankio)

One account creates one configuration entry. Each authorised tank appears as a separate device with six sensors.

| Sensor | What it shows |
| --- | --- |
| Level | Percentage of usable capacity |
| Volume | Water remaining in litres |
| Last valid reading | Time of the last valid measurement |
| Estimated battery | Battery percentage, when reported |
| Probe status | Most recent status reported by Tankio |
| Last diagnostic | Time of the last diagnostic |

**Reading frequency.** Home Assistant checks the cloud every five minutes. New measurements arrive on the sensor’s own reporting schedule. For instance, a sensor reporting every six hours can show the same reading across many polls. Check the last valid reading before acting on the volume.

## Example dashboard

Use a gauge card for the level and an entities card for the volume and the reading time. Replace the three example entity IDs with those shown on your tank's device page.

```yaml
type: vertical-stack
cards:
  - type: gauge
    name: Rainwater
    entity: sensor.garden_level
    min: 0
    max: 100
    severity:
      red: 0
      yellow: 15
      green: 35
  - type: entities
    entities:
      - sensor.garden_volume
      - sensor.garden_last_valid_reading
```

## Optional alerts

The two automation blueprints install separately. Copy the [blueprint files](blueprints/automation/tankio) to `/config/blueprints/automation/tankio/`, reload automations and create an automation from each blueprint you want under **Settings → Automations & scenes → Blueprints**.

* [Low water](blueprints/automation/tankio/low_water.yaml) creates a notification in Home Assistant when the volume crosses below a threshold such as **500 L**. Select the volume sensor and check that its display unit is **L**. The rule responds to a crossing, so an already low tank may not trigger a new alert on setup.
* [Overdue reading](blueprints/automation/tankio/stale_reading.yaml) checks the **Last valid reading** timestamp every 15 minutes. Set a delay above the normal reporting interval. The default is 24 hours. A fresh measurement clears this notice on the next check. Unavailable timestamps are skipped.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Tank missing or unavailable | Check that the selected key still has access to that tank. Compare with the Tankio app. |
| Key rejected | Create a new key for the same account and tanks, revoke the old key and complete reauthentication in Home Assistant. |
| Rate limit | Let the integration retry after the delay supplied by Tankio. |
| Delayed measurements | Compare the time of the last valid reading with the reporting interval in the app. |

For a software issue, include the integration version, the Home Assistant version and the steps to reproduce it. Keep API keys, account identifiers, addresses and tank names private. For account and hardware support, contact [Tankio](mailto:contact@tankio.be).

## License and branding

The integration code, documentation and automation blueprints are available under the [MIT License](LICENSE).

Maxence Renglet reserves all rights to the Tankio name and logos, including the artwork in [brand](custom_components/tankio/brand). The MIT License excludes these brand assets and grants no trademark rights. The included icons may be displayed in Home Assistant and its catalog to identify this Tankio integration. For other branding requests, contact [Tankio](mailto:contact@tankio.be).
