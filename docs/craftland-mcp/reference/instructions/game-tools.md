> Nguồn: instructions://game-tools. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Game Tools

Tools prefixed with `game-` provide build and console functionality.

## Build
Use `game-build` to compile and package the game project. The call blocks until the build finishes (may take a while). Returns `{ success, error?, outputPath? }`.

## Console Logs
- `game-console-get-logs`: snapshot of the editor console buffer. Supports filtering by `type` (info/warning/error), `category` (editor/client/server/ai/system/build/resource/release), `keyword`, and `limit`. Logs with entity/gfile pin include a `pin` field.
- `game-console-clear`: clear all logs.
- `game-console-subscribe`: enable/disable real-time log streaming via MCP logging notifications. When enabled, each new log entry is pushed as a `notifications/message` with `logger` = `"console/<category>"` and `data` containing the full log entry.
- `game-console-add-log`: add a log entry with category "ai". Supports optional `pin` with `gfileId` and `entityId` so the user can double-click the log in the console to navigate to the referenced asset or entity.

