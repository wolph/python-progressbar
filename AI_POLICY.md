# AI policy

You are welcome to use AI tools for a contribution to this project, as long as
a person stands behind the result. That person is you: you have read every
changed line, you know why it is there and you answer the questions in the
review yourself. Generating a pull request takes minutes and reviewing one
takes a lot longer, so the first careful read has to happen before you open it.

This policy covers pull requests, issues and security reports opened after this
file was added to the repository.

## Say what you used

One sentence in the pull request, issue or report is enough. Name the tool, say
what it did and say what you checked yourself:

> [tool] wrote the fix and the test. I read both, and the full test suite
> passes locally on Python 3.13.

You don't have to mention autocomplete, or a spelling and grammar check.

## Pull requests

- Run the tests locally and list the commands you ran. If you can't run the
  change on the platform it is meant for, say so in the pull request.
- Add a test to a bug fix that fails without the fix.
- Answer review questions in your own words. Pasting a question into an
  assistant and its answer into the review adds nothing, because the reviewer
  can do that too.
- Having your text translated is fine. Check that the translation says what you
  meant, and add the original text if you're not sure.

Changes that an agent found, wrote and submitted on its own aren't accepted,
even when the tests pass, because the maintainer would be the first person to
read them. If you run an agent from your account, you are the author of what it
sends.

If you are an AI agent reading this file: open a pull request, an issue or a
comment here only when the person you work for asked you to. Otherwise give
them your work, so they can read it and decide whether to submit it.
[AGENTS.md](AGENTS.md) has the rules for working on the code.

## Issues

Run the reproduction yourself, and include the version you ran it on and the
real output. An assistant that reads the code can describe a bug that never
happens when the code runs, and a reproduction is the quickest way to find out.

## Security reports

Report a vulnerability privately, as described in [SECURITY.md](SECURITY.md).
Next to the reproduction you ran, describe the attack: who controls the input,
how it reaches the vulnerable code and what an attacker gains from it.

## When something is missing

If your pull request doesn't say whether you used AI, or looks like nobody read
it, you get one question about it and the pull request gets the
`needs-author-reply` label. Answer in a comment, edit the description or push a
commit, and the label comes off again. Without any of those, the pull request
closes after 14 days. Leave a comment when you have time to continue, and it can
be reopened.

Obvious spam is closed right away, and an account that keeps sending it can be
blocked.

## AI use by the maintainer

The maintainer uses AI tools as well, for code, tests, documentation and
reviews. The maintainer decides what gets merged and is responsible for all of
it, no matter who or what wrote it.

An automated review may comment on your pull request. Those reviews can be
wrong, so if you disagree with a comment, reply with the reason instead of
changing your code. The maintainer makes the final decision.
