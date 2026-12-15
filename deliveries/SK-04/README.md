# Bellwake • where oak meets water
**SK-04 · Kai · B5 · model candidates for CORE**  
[Receipt](v001.json) • [Assembly](ASSEMBLY.md) • [Rebuild](REBUILD.md) • [Progress](STATUS.md) • [59 ZIP entries including checksum ledger](SHA256SUMS.txt)

![Finn’s cutter on a triple span](proof/B5-dock.jpg)

Nine metres of warm, pegged oak. Open to the lake, no buildings at the berth. The dark banded fender sits level with the cutter sill, leaving the transfer line clear. These are renders of imported game meshes, not concept art or in-engine imagery. The top frame uses Finn’s earlier cf11f1cf dry fit; the threshold below is the 48297551 retest.

![Crossing at the new sill](proof/B5-boarding.jpg)

## Three original model IDs

|Part|Triangle counts (0 / 1 / 2)|Portfolio|Orthographic views|Reimport & collision|
|---|---:|---|---|---|
|QUA-01 • Deck|7,608 / 728 / 264|[Perspective](proof/QUA-01-study.jpg) • [Wire](proof/QUA-01-wire.jpg)|[front](proof/QUA-01-front.jpg) • [side](proof/QUA-01-side.jpg) • [rear](proof/QUA-01-rear.jpg)|[11 boxes](qa/QUA-01.json)|
|QUA-02 • Pile cluster|4,048 / 1,296 / 416|[Perspective](proof/QUA-02-relief.jpg) • [Wire](proof/QUA-02-wire.jpg)|[front](proof/QUA-02-front.jpg) • [side](proof/QUA-02-side.jpg) • [rear](proof/QUA-02-rear.jpg)|[20 boxes](qa/QUA-02.json)|
|QUA-03 • Fender|2,224 / 472 / 192|[Perspective](proof/QUA-03-hero.jpg) • [Wire](proof/QUA-03-wire.jpg)|[front](proof/QUA-03-front.jpg) • [side](proof/QUA-03-side.jpg) • [rear](proof/QUA-03-rear.jpg)|[1 boxes](qa/QUA-03.json)|
  
[Three-bay WIP](proof/QUA-01-WIP.jpg) • [Aligned modules](proof/QUA-01-snap.jpg) • [Treenails & wear](proof/QUA-01-detail.jpg) • [On the lake](proof/B5-context.jpg)  
MAT-05 · [Long grain](proof/Long_color.jpg) / [normal](proof/Long_normal.jpg) • [Cut end](proof/End_color.jpg) / [normal](proof/End_normal.jpg) • [Procedural map source](source/grain.py)

![Load path and pier geometry](proof/B5-dry.jpg)

[32 bearing checks](qa/Bearing.json) • [Load section](proof/B5-bearing.jpg) • [Axis check](qa/Axis.json) • [Cutter contact and support](qa/Mating.json) • [Clearance proof](qa/BoardingClearance.json)  
![Lake datum and nominal character scale](proof/B5-scale.jpg)

**Not a grounded installation.** The anchor is 1.30 m higher than this deck. Even before allowing embedment, the post bottoms sit 5.10 m above the only centre sample. [CORE decision required](https://github.com/DPINE8302/Skykeeper/issues/7#issuecomment-7742457299). No terrain or foundation edits. Only the three kit parts are supplied; the cutter is in SK-01. SHA256SUMS describes the immutable OneDrive ZIP contents, not these compact Git previews or additional shoot angles.
