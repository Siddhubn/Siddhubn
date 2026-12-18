# Setup: Siddhubn Engineering Console

1. Extract this ZIP. Copy its contents, including the hidden `.github` directory, to the root of your existing public `Siddhubn/Siddhubn` profile repository. Preserve the paths. Back up your old README first. Do not replace unrelated existing files or workflows without reviewing them.
2. Commit and push the files to your default branch. The custom SVG header, engineering diagram and footer display immediately. The contribution graphics initially show an explicit waiting message, not fake contribution data.
3. Open the repository's **Actions** tab, select **Refresh profile visuals**, choose your default branch and click **Run workflow**. Enable Actions if needed. The workflow uses the repository-scoped `GITHUB_TOKEN`; no personal access token or paid account is required for this setup. The repository must allow the workflow to write contents. Protected branches or organization policies can prevent the push; review settings rather than bypassing protections.
4. After a successful run, refresh your GitHub profile. The 3D SVG and animated snake are updated daily (approximately 03:07 IST, subject to GitHub scheduling). The snake is in a collapsible section. Generated data depends on what the GitHub token can see; private contributions may not be included.

## Optional

- All original artwork is editable SVG source. No JavaScript, iframe, custom CSS on the README page, external GIF host or personal API key is required. The isometric stack is conceptual artwork, not a chart of actual activity.
- Icons and badges use skillicons.dev and shields.io; if those services are unavailable, the alt text remains. The profile graphics themselves are committed to your repo.
- The 3D and snake generators are third-party Actions pinned to full commit SHAs. They run with read-only repository access. A separate job publishes only the three generated SVGs. No new secret is required.
- Featured project titles link to public repositories where verified. Do not add employer, client or internal project details without permission.
- To change the name, role or year later, edit README.md and assets/hero.svg. The footer is also editable.

## Upstream tools

- https://github.com/yoshi389111/github-profile-3d-contrib (MIT)
- https://github.com/Platane/snk (see its license)
- https://skillicons.dev and https://shields.io

The workflow has not been executed on your GitHub account. The files have been prepared for you to review and install.
