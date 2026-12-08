# A Game That Is Specified or Built

Read this from step 1 of [`SKILL.md`](SKILL.md), when a project file
specifies the screen, the system or the game that the request names, or
code builds it. Step 1 names the two files that are input and do not count.
The spec is then an audit: it describes what exists and lists what the
rules find missing.

- **Describe, with the owner.** Each section or part gives a short
  description that cites the owner file and line.
- **Cite, do not copy.** A table or a value that another project file owns
  stays in that file. The spec gives the file and line.
- **The code wins.** When the docs and the code disagree, describe the code
  and the data, and name the doc line that is out of date. Leave that doc
  as it is.
- **Not recorded.** When the project has no record of a number that a rule
  asks for, write "not recorded" and name the test that gives it.
- **Gaps.** After the description, list each rule of the skill that the game
  does not meet, as a gap with its file and line.
- **Proposals.** Propose a change only for the part that the request asks
  to design or review. Mark each proposed line.
- **Reasons.** A built value cites the reason that the project records, or
  says "reason not recorded".
- **Other owners.** When docs in the design folder own parts of the subject,
  ask once for all of them: keep them as the owners and link to them, or
  write a new file that names each section it replaces.
