# 1.7: The train arrival runs above 60 frames a second at 1080p, and at 1440p with the normal drawing size

| | |
|---|---|
| Date | 2026-12-26 |
| Task | 1.7 |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `main` at `cb55a64`, scene `Art/GodotLook/train_look/scenes/town_arrival.tscn` |
| Result | Works. At 1440p with the scene's own setting, the wide views fall to about 50 frames a second |

## What was done

- The 36-second arrival was played twice at each size, with the screen sync limit off, and every frame was timed.
- It ran at the scene's own drawing size (1.5x) and at the size our game uses (1x). 1.5x draws the picture at one and a half times the size and shrinks it. At 1440p that is really 3840x2160.
- Nothing in the scene was changed.

## Evidence

Second pass of each run, on an RX 6700 XT, Ryzen 7 7745HX and 16 GB of RAM:

| Screen size | Drawing size | Average | Slowest second | Slowest 1% of frames | Longest frame | Frames slower than 60 fps |
|---|---|---|---|---|---|---|
| 1920x1080 | 1.5x | 110 fps | 74 fps | 74 fps | 14.1 ms | 0% |
| 2560x1440 | 1.5x | 72 fps | 48 fps | 48 fps | 21.9 ms | 33% |
| 1920x1080 | 1x | 162 fps | 110 fps | 99 fps | 11.0 ms | 0% |
| 2560x1440 | 1x | 127 fps | 86 fps | 84 fps | 12.5 ms | 0% |

**It is slowest in the wide views and while the train brakes.** Gray areas mark those shots.

![Frames a second through the arrival](speed.png)

**The graphics card is the limit.** At 1440p and 1.5x it needs 13.6 ms a frame, and the processor's drawing work takes 0.5 ms. The scene has 2.4 million triangles and uses up to 2.4 GB of graphics memory.

**The runs repeat.** A second run of both 1.5x tests gave the same averages, 110 and 72.

**First pass:** averages were within about 2 fps. The longest frame at the start was 20 to 32 ms, and one repeat had a single 39 ms frame.

**The difference in the picture is small.** The same view at 1440p, with 1x on the left and 1.5x on the right. Look at the railings and the fine lines on the roofs.

![1x and 1.5x side by side](sharp.jpg)

**The whole scene was there.** The train, houses, smoke and blue light showed in the arrival pictures of every run, and there were no script errors.

![The train standing behind the station](arriving.jpg)

The script that measured this is `measure_arrival.gd` in this folder.

## Not tested

- Walking through the town. The game camera was measured standing still, but the hero starts under the station roof, which fills the view.
- 1440p by eye. The monitor is 1920x1080 at 240 Hz. The picture was drawn at the full size, but part of the window was off the screen.
- Heroes, enemies or a battle in the town. Those will cost more.

## Problems and choices

- Chrome, Discord, Steam and an idle Blender were open. The processor was under 5% busy. The graphics card was 10% and 17% busy before the first two runs, and the repeats without that gave the same averages.
- From the 25 m game camera, the station's clock dome hides the hero at the starting point.

## Next

Use 1.5x at 1080p and 1x at 1440p on this card, or make it a quality setting. Then measure a walk through the open streets.
