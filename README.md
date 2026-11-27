# oai-nr-ue

OpenAirInterface's 5G UE (`nr-uesoftmodem`) from [nayreed/openairinterface5g](https://github.com/nayreed/openairinterface5g), branch `aiot-rfsim`: OAI with 3GPP Rel-19 Ambient IoT (TS 38.291, 38.391), with the UE as an A-IoT Reader (TR 38.769 topology 2) configured by RRC and kept across handover, re-establishment and release.

Built and pushed by the fork's A-IoT CI (`.github/workflows/aiot-ci.yml`). `:latest` moves only after every test of a run has passed.

## Tags

| Tag | Is |
|:--|:--|
| `latest` | the newest `aiot-rfsim` commit that passed CI |
| `<commit>` | an `aiot-rfsim` commit, its first 8 characters, e.g. `2de03a49` |

```bash
docker pull ghcr.io/nayreed/oai-nr-ue:latest
```

## Run

The image runs as OAI's NR UE image does: `entrypoint.sh` fills a configuration from the environment, then starts `nr-uesoftmodem` with `USE_ADDITIONAL_OPTIONS`. The A-IoT deployments in the fork's `ci-scripts/yaml_files/5g_rfsimulator_aiot*` run it with the OAI 5G core, `oai-gnb` and [`oai-amber`](https://github.com/nayreed/oai-amber-image):

```bash
# in a checkout of the fork
REGISTRY=ghcr.io/nayreed/ TAG=latest AMBER_IMG=ghcr.io/nayreed/oai-amber:latest \
  docker/scripts/aiot_check_deployment.sh ci-scripts/yaml_files/5g_rfsimulator_aiot_t2_sa
```

It runs the deployment and checks it as CI does; each deployment's own `README.md` says what it shows.

## Related images

- [oai-gnb](https://github.com/nayreed/oai-gnb-image): the gNB, from the same commit
- [oai-amber](https://github.com/nayreed/oai-amber-image): the A-IoT Reader, Tags and rfsim hub
