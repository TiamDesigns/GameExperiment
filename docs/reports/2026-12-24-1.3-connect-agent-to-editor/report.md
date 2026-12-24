# 1.3: An agent can build and play a level in the Unreal editor

| | |
|---|---|
| Date | 2026-12-24 |
| Task | 1.3 |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `claude/project-thread-aadpqx` at `188be37` |
| Result | Partly works: proven on the 16 GB PC, not on the second PC |

## What was done

- Connected an agent to the editor with Epic's own Unreal MCP plugin, which comes with Unreal 5.9.
- Used that connection to build the train test level, play it and take pictures.
- Wrote a setup guide, [unreal-agent-setup.md](../../unreal-agent-setup.md).

## Evidence

### The agent built this level

![The train test level, with a train, track, crates and posts](level-built-by-agent.png)

*Everything here was placed through the connection: ground, light, track, train, camera, cubes and posts.*

### The 16 GB PC stays usable

| Measured while the level was playing and being recorded | Result |
|---|---|
| Frame rate in a 1014 x 550 window | about 116 to 119 frames per second |
| Memory used by the editor | about 3.5 GB |

These were measured on the first version of the level, before the follow camera.

```
UnrealEditor.exe   3,527,300 K
"fps": 119.45
```

## Not tested

- The second PC.
- The guide's client setup command. The agent talked to the editor with its own small script instead.
- Full-screen frame rate, or a level with real models.

## Problems and choices

- The connection lets an agent run any Python in the editor. It is off unless the editor is started with it.
- Builds run 2 files at a time on this PC when other apps use the memory, so close large apps first.

## Next

Follow the guide on the second PC and ask an agent to add a cube to an empty level.
