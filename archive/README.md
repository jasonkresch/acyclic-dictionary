# The initial record

The research kit began as a local Git repository before publication. This directory preserves that earlier history so the original commits remain recoverable. The two histories have different commit identities. The prediction file in both histories has the same contents. The live project continues on GitHub's main branch.

The file initial-history.bundle contains only the committed project files, history and two annotated tags. Its SHA-256 digest is `c0caf285b41f392120e4d768db6e0737276ed6ebdda62fbe1023aa9dfbb407fa`.

To recover the first version from the root of a GitHub clone, run the following commands.

```sh
git bundle verify archive/initial-history.bundle
git clone --branch main archive/initial-history.bundle ../acyclic-initial
git -C ../acyclic-initial fsck --full
git -C ../acyclic-initial rev-parse 'predictions-v1^{commit}'
git -C ../acyclic-initial rev-parse 'v0.1.0^{commit}'
cmp research/prestudy/Predictions-v1.md ../acyclic-initial/research/prestudy/Predictions-v1.md
```

| Record | Commit |
| --- | --- |
| Offline prediction tag | 0719d655b3e6e9054c8e0309954345b066e4a83a |
| Offline research kit v0.1.0 | afc74d081d3a2e4b2e803aa7f876ac0f642f764e |
| GitHub prediction commit | e784becfadf4f5a2f8bb0f15737a72104adb1e44 |

The GitHub edition adds the separation policy, updates the project documentation and points the preservation script at the public history. The prediction file is unchanged. The earlier archive contains unblinded prototypes. Keep it outside the construction environment.
