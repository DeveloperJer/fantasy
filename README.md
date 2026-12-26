# Streamer Tracker

Tracks what your would-be streamers actually score, using your ESPN league's scoring.

## Setup (on a computer)
1. Create a new **public** GitHub repo (free GitHub Pages needs it public).
2. **Add file > Upload files**: upload `update.py`, `requirements.txt`, `picks.json`, `README.md` and the `site` folder.
3. **Add file > Create new file**, name it exactly `.github/workflows/update.yml`, and paste in that file's contents.
   (The `.github` folder is hidden on many computers, so drag-and-drop can miss it.)
4. **Settings > Pages > Source: GitHub Actions**.
5. **Settings > Secrets and variables > Actions > New repository secret**. Add:
   - `LEAGUE_ID`: the number after `leagueId=` in your league's web address
   - `ESPN_S2` and `SWID` (private leagues): log in at espn.com, open developer tools,
     go to Application (Chrome) or Storage (Firefox/Safari) > Cookies, and copy the
     `espn_s2` and `SWID` values. Keep the braces on SWID.
6. **Actions > Update tracker > Run workflow**. When it turns green, the run shows your page link.

**Those two cookies act like your ESPN password. Only put them in Secrets, never in a file or a chat.**
The page itself is public: it shows player names and scores, not your league ID or members.

## Logging picks
Edit `picks.json` on GitHub. Use the player's name as ESPN spells it, and today's date as `start`.
Add `end` when you would have dropped them.

    [
      {"name": "Player One", "start": "2026-12-26"},
      {"name": "Player Two", "start": "2026-12-26", "end": "2027-01-01"}
    ]

Log picks before their games, or the average will look better than real life.
The page updates when you save, and once a day. Games where a player sat out are not counted.

If the run fails with an access error, the cookies expired or were copied wrong.
