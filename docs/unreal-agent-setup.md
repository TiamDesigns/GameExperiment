# Connect an agent to the Unreal editor

This is task 1.3. It uses Epic's own plugin, Unreal MCP, which comes with Unreal 5.9 and is already on. It is experimental, so stay on 5.9 until the first test is finished.

## Start it

1. Close any open Unreal Editor.
2. Build the project if the C++ changed.
3. In the repo's top folder, start the editor with the connection on:

   ```powershell
   & "C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" "$PWD\NightTrain.uproject" -ModelContextProtocolStartServer
   ```

The editor then listens on `http://127.0.0.1:8000/mcp`, and only programs on the same PC can reach it. Without that last option, the connection stays off.

An agent connected this way can run any Python in the editor, so only connect agents you trust.

## Point your agent at it

In the editor's console, run `ModelContextProtocol.GenerateClientConfig ClaudeCode`. `Codex` and `Gemini` also work as the name. Then restart the agent in the repo's top folder.

## If Windows blocks the game

If the editor says that the game module `NightTrain` could not be loaded, look in `Saved/Logs` for `GetLastError=4551`. That means Smart App Control, a Windows security feature, blocked the file that was just built. Tell your person. An agent must not turn it off or work around it.
