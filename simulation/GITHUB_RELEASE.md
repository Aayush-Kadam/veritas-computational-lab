# GitHub release readiness

No Git remote is configured and nothing has been published. After creating an empty
public repository at the intended URL and reviewing the allowlisted ZIP, run commands
equivalent to:

```text
git remote add origin <REPOSITORY_URL>
git push -u origin experiment/m8-congestion-discipline
git push origin m8.5-agent-simulator m8.6-computational-experiment m8.7-veritas-lab m8.8-computational-release
```

Do not force-push. Before pushing, replace the generic contributor metadata in
`CITATION.cff` and `.zenodo.json`, add the final `repository-code` URL, verify license
ownership, and decide whether this development branch should become `main` through a
normal branch/merge workflow.
