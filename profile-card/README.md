# Wayne profile card

The preview branch runs on changes to the renderer or workflow. It uploads a single WebP artifact with read-only repository permissions. It cannot run the publish job. The existing README and Metrics workflows are untouched.

On main the workflow checks every hour at minute 17 UTC. GitHub can delay scheduled runs. The card is a snapshot, and clients can cache it. A manual run is also available on the default branch. Only a changed profile.webp is committed. The profile README embeds that file above a manually maintained timeline.

Each run fetches Steam GetRecentlyPlayedGames using the repository secrets STEAM_TOKEN and STEAM_USER_ID (SteamID64 corresponding to the printed friend code). Only positive playtime_2weeks values count. Up to four games are sorted by minutes. Headers refresh from the Steam store with a logo fallback. No local histories, example data or total playtime values enter the render.

GitHub GraphQL uses METRICS_TOKEN or the workflow token. The calendar and yearly contribution count follow GitHub. The commit count sums totalCommitContributions over non-overlapping calendar years visible to that token. The account age uses Shanghai calendar days.

The card follows the first eight characters in wayneE's AniList favorites, in the exact order returned by AniList. Reordering favorites takes effect on the next successful refresh. Images and names reload every run. EmoGdream supplies the current sticker catalog. Eight families and one of 4,096 routes rotate by Shanghai date. Text, contact details, colors and layout are editorial.

Required API errors fail the job before publication. Review workflow logs for the Steam minute values and fetched item counts. No secrets or raw API responses are included in artifacts.

Local checks use python -m unittest discover -s profile-card. Live rendering requires gh authentication, Steam environment variables, Python 3.12+, the packages in requirements.txt and Playwright Chromium. Run live.py before render.py.

Credits: ywh555hhh/EmoGdream, AniList, Steam, Simple Icons, Font Awesome and Nunito. Assets retain their respective rights.

The Japanese heading uses a [Zen Maru Gothic](https://fonts.google.com/specimen/Zen+Maru+Gothic) 900 subset for 私の推し. The SIL Open Font License is included in assets/zen-maru-license.txt.
