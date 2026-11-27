<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/nayreed/oai-nr-ue-image/main/assets/banner-dark.svg">
    <img src="https://raw.githubusercontent.com/nayreed/oai-nr-ue-image/main/assets/banner-light.svg" alt="oai-nr-ue: the 5G UE that reads Ambient IoT Tags" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://www.3gpp.org/dynareport/38291.htm"><img src="https://img.shields.io/badge/3GPP-Rel--19%20Ambient%20IoT-0f8a6a?style=flat-square" alt="3GPP Rel-19 Ambient IoT"></a>
  <a href="https://www.3gpp.org/dynareport/38769.htm"><img src="https://img.shields.io/badge/UE%20Reader-Rel--20%20experimental-bf8700?style=flat-square" alt="UE Reader: Rel-20, experimental"></a>
  <a href="https://www.3gpp.org/dynareport/38391.htm"><img src="https://img.shields.io/badge/TS%2038.391-V19.4.0-0f8a6a?style=flat-square" alt="TS 38.391 V19.4.0"></a>
</p>
<p align="center">
  <img src="https://img.shields.io/badge/ghcr.io-nayreed%2Foai--nr--ue-24292f?style=flat-square&logo=docker&logoColor=white" alt="ghcr.io/nayreed/oai-nr-ue">
  <img src="https://img.shields.io/badge/platform-linux%2Famd64%20(AVX2)-24292f?style=flat-square" alt="linux/amd64 with AVX2">
  <img src="https://img.shields.io/badge/base-Ubuntu%2024.04-24292f?style=flat-square&logo=ubuntu&logoColor=white" alt="Ubuntu 24.04">
  <a href="https://github.com/duranta-project/openairinterface5g/blob/develop/LICENSE"><img src="https://img.shields.io/badge/license-CSSL%20v1.0-24292f?style=flat-square" alt="License CSSL v1.0"></a>
</p>

**oai-nr-ue** is OpenAirInterface's 5G UE that can **read Ambient IoT Tags itself**. Configured by its gNB, the UE
pages battery-free A-IoT devices in its own carrier, decodes their backscattered answers, and sends what it reads to
the network over its own PDU session. The UE becomes a Reader that goes wherever the phone goes: topology 2 of
TR 38.769, which 3GPP is standardizing in Rel-20.

It is also OAI's NR UE, unchanged in everything else: the same entrypoint, configuration files and options, so it
replaces `oaisoftwarealliance/oai-nr-ue` by changing one image name. The Reader stays off until it is configured.

> [!NOTE]
> This is not an official OpenAirInterface image. It is built from `nayreed/openairinterface5g` (branch `aiot-rfsim`),
> a fork of [Duranta OpenAirInterface](https://github.com/duranta-project/openairinterface5g). OAI's own UE image is
> [`oaisoftwarealliance/oai-nr-ue`](https://hub.docker.com/r/oaisoftwarealliance/oai-nr-ue).

> [!IMPORTANT]
> The UE as Reader is **Rel-20 work in progress, and experimental here**. Rel-19 has only the gNB as Reader
> (TS 38.300 §16.23.1). The Tag link itself is Rel-19's (TS 38.291, TS 38.391). Rel-20 says the UE Reader's resources
> come "via Uu RRC signaling" (RP-262237 §4.1) but has not fixed that message yet, so here the gNB and the UE read the
> same `ue_reader_*` values from their configurations: RRC delivery is not modelled.

## Why oai-nr-ue

- **A Reader that moves.** The UE reads the Tags around it and forwards their data through the 5G core like any other
  traffic. No fixed Reader infrastructure is needed where the UE goes.
- **Follows the RRC connection.** The Reader runs only while the UE holds a configuration valid in its serving cell
  (TR 38.769 §6.3.6). It starts after AS security, stops at a radio link failure, a handover command or a release, and
  starts again in the handover's target cell, after a re-establishment and after a reconnection.
- **Proven through mobility, end to end.** Every CI run takes the UE Reader through three F1 handovers between two
  cells, a forced radio link failure and re-establishment, a release to RRC_IDLE and a reconnection, with the OAI 5G
  core. In the latest run the network received 2,364 of the 2,367 Tag messages the UE decoded; the 3 missing were in
  flight at the third handover.
- **Shares the UE's own airtime safely.** A-IoT runs in occasions the gNB configures, and a collision policy decides
  whether NR or A-IoT wins a slot they both want.
- **A drop-in for OAI's UE.** On 2026-11-27, OAI's own `5g_rfsimulator` deployment ran unchanged with this image and
  `oai-gnb`: the UE registered, got its address and pinged the data network with no loss.

## What it does

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/nayreed/oai-nr-ue-image/main/assets/overview-dark.svg">
    <img src="https://raw.githubusercontent.com/nayreed/oai-nr-ue-image/main/assets/overview-light.svg" alt="An A-IoT deployment: the UE from oai-nr-ue as the Reader, the gNB from oai-gnb, rfsim_hub, Tags, a CW node and amber.sink from oai-amber, and OAI's 5G core" width="100%">
  </picture>
</p>

The gNB gives the UE its Reader configuration: the PCI it is valid in, the R2D and D2R PRBs, the occasions and the
maximum R2D power. Once the UE is connected and secured, it sends R2D frames in its uplink PRBs and decodes the Tags'
D2R answers, with SIC if configured. Each message it decodes goes as Tag data to `data_dest`, an address in the data
network where [`amber.sink`](https://github.com/nayreed/oai-amber-image) writes `tag_data.csv`.

## Features

| Feature | Settings (`aiot` section) | Reference |
|:--|:--|:--|
| The Reader's configuration from the gNB: PCI, PRBs, occasions | `ue_reader_pci`, `ue_reader_r2d_*`, `ue_reader_d2r_*`, `ue_reader_occasion_*` | RP-262237 §4.1; content not specified |
| Set up and released with the RRC connection, handovers included | — | TR 38.769 §6.3.6, scenario 2, Option 1 |
| A-IoT occasions beside NR, and who wins a shared slot | `ue_reader_occasion_*`, `collision_policy` | the UE's own choice |
| R2D power: the lower of the gNB's maximum and the UE's 23 dBm | `ue_reader_r2d_max_power_dBm`, `--ue-max-power` | RAN1#126bis; TS 38.101-1 Table 6.2.1-1 |
| Reader MAC and its protocol | `protocol`, `params`, `nodes` | TS 38.391; protocol policy is this code's own |
| D2R receiver with SIC | `d2r_sic`, `d2r_noise_counts` | TS 38.291 §6.1; receiver: this code's choice |
| The UE's own carrier for the Tags | `r2d_carrier` | TR 38.769 study case |
| Tag data up the PDU session | `data_dest` | not specified |
| Half of a gNB's split Reader: its R2D or its D2R | `serve_port`, `r2d_prb_start`, ... | topology 3, not specified |

## Status

| Deployment | Status |
|:--|:--|
| Topology 2: the UE reads the Tags and forwards their data, with or without the OAI 5G core | ![Rel-20 experimental](https://img.shields.io/badge/Rel--20-experimental-bf8700?style=flat-square) D2T2-B |
| Topology 2 with two cells: the UE Reader across F1 handovers | ![Rel-20 experimental](https://img.shields.io/badge/Rel--20-experimental-bf8700?style=flat-square) |
| Topology 2, the UE sends the carrier itself | ![study case](https://img.shields.io/badge/TR%2038.769-study%20case-8250df?style=flat-square) |
| Topology 3: the UE sends the gNB's R2D, or receives its D2R | ![not specified](https://img.shields.io/badge/3GPP-not%20specified-6e7781?style=flat-square) TR 38.848 §4.2.1.3 only |

## Quick start

Pull it:

```bash
docker pull ghcr.io/nayreed/oai-nr-ue:latest
```

**As OAI's UE.** Point any OAI deployment at this registry. With OAI's public RF-simulator deployment:

```bash
git clone --depth 1 https://github.com/duranta-project/openairinterface5g
cd openairinterface5g/ci-scripts/yaml_files/5g_rfsimulator
export REGISTRY=ghcr.io/nayreed/ TAG=latest
docker compose up -d mysql oai-amf oai-smf oai-upf oai-ext-dn   # then wait until docker compose ps shows them healthy
docker compose up -d oai-gnb
docker compose up -d oai-nr-ue
docker exec rfsim5g-oai-nr-ue ping -I oaitun_ue1 -c 5 192.168.72.135
```

**As an A-IoT Reader.** The UE and its gNB ([`oai-gnb`](https://github.com/nayreed/oai-gnb-image)) take the same
`ue_reader_*` values; the UE adds its protocol and where its Tag data goes. From the options CI runs with:

```bash
--aiot.ue_reader_pci 0 \
--aiot.ue_reader_r2d_prb_start 13 --aiot.ue_reader_r2d_n_rb 1 \
--aiot.ue_reader_d2r_prb_start 15 --aiot.ue_reader_d2r_n_rb 7 \
--aiot.ue_reader_occasion_period_slots 20 --aiot.ue_reader_occasion_offset_slots 2 --aiot.ue_reader_occasion_n_slots 10 \
--aiot.ue_reader_r2d_max_power_dBm 23
# the UE only:
--aiot.protocol broadcast --aiot.nodes 0,1,2,3 --aiot.d2r_sic 1 --aiot.data_dest 192.168.72.135:38391 --aiot.output_dir /out
```

The gNB's `ul_prbblacklist` must hold the R2D and D2R PRBs (here 12 to 21). The Tags, the CW node, the shared air and
the sink come from [`oai-amber`](https://github.com/nayreed/oai-amber-image), whose `amber-compose` writes the whole
deployment from one scenario file.

## Tags

| Tag | Is |
|:--|:--|
| `latest` | the newest `aiot-rfsim` commit whose CI run passed |
| `<commit>` | one `aiot-rfsim` commit, its first 8 characters, e.g. `2de03a49`: pin this for reproducible runs |

Use `oai-nr-ue` and `oai-gnb` with the same tag: the UE Reader's configuration has to match on both sides.

## Image details

| | |
|:--|:--|
| Platform | `linux/amd64`, any x86-64 CPU with AVX2 (built for `-march=haswell`, GFNI off) |
| Base | Ubuntu 24.04 |
| Size | about 170 MB compressed |
| Program | `/opt/oai-nr-ue/bin/nr-uesoftmodem`, started by OAI's `entrypoint.sh` |
| Radios | rfsimulator, with OAI's UHD 4.8 and BladeRF libraries; the A-IoT Reader is tested on rfsimulator only |
| Labels | `org.opencontainers.image.revision` is the commit it was built from |

## Related images

| Image | What it adds |
|:--|:--|
| [`ghcr.io/nayreed/oai-gnb`](https://github.com/nayreed/oai-gnb-image) | the gNB, from the same commit, which configures the UE Reader and can be a Reader itself |
| [`ghcr.io/nayreed/oai-amber`](https://github.com/nayreed/oai-amber-image) | the Tags, the CW node, `rfsim_hub`, `amber.sink` and `amber-compose` |
| [`oaisoftwarealliance/oai-amf`, `oai-smf`, `oai-upf`](https://hub.docker.com/u/oaisoftwarealliance) | OAI's 5G core, unchanged |

## Documentation

In the fork (`nayreed/openairinterface5g`, branch `aiot-rfsim`, access on request): `openair1/PHY/AIOT/README.md` (the
UE Reader, its lifecycle and every key), `ci-scripts/yaml_files/5g_rfsimulator_aiot_t2*/README.md` (the topology 2
deployments, where they depart from Rel-20, and their limits). For the UE itself:
[OAI's documentation](https://github.com/duranta-project/openairinterface5g/blob/develop/doc/README.md).

## License

OpenAirInterface is distributed under the
[Collaborative Standards Software License v1.0](https://github.com/duranta-project/openairinterface5g/blob/develop/LICENSE)
(CSSL); see its [NOTICE](https://github.com/duranta-project/openairinterface5g/blob/develop/NOTICE) for the other
licenses in the software. The image also contains Ubuntu packages and other third-party software under their own
licenses. You are responsible for complying with all of them when you use, change or redistribute the image.

OpenAirInterface and Duranta are the names of their owners. This image is not affiliated with or endorsed by the
OpenAirInterface Software Alliance or LF Networking.
