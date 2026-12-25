# polishedwiki
#### [Site](https://polishedwiki.github.io/)
A self-updating dex site for the Polished Crystal Showdown mod.

> [!IMPORTANT]
> The site template is primarily designed to support only this singular mod. It might support others out of the box but expect the possibility of needing to change the codebase.

## Setup
1. Open `config.py` and set the `repo` value to the pokemon-showdown server repository, `sprite_url` to the directory of any custom sprites, `mod` to the name of the mod folder the wiki will pull data from, and `title` to something appropriate for the site.
2. You may also want to change `pages/assets/favicon.ico` to a custom icon.

## Github Pages
If you'd wish to have the wiki automatically hosted on pages, there is a workflow available:
1. Follow the steps above to create the repo, matching the standard `[name].github.io` format for the repo name.
2. Go to **Settings > Pages** and set **Branch** to `gh-pages`

That's it! The site will automatically rebuild on new commits. If you need to manually force a rebuild (for example, if the showdown mod is updated without any changes on this repo) go to **Actions > Build and Deploy** and select **Run workflow**.

## Building (local)
Creating the site is simple: run `build.py` from the root of the repo, and the new `_site` directory will contain all the page files. Point a webserver there, or copy it etc. There are no other dependencies or requirements, since the site is pure HTML/JS/CSS.
