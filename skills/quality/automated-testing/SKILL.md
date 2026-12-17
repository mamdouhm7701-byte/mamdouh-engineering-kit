---
name: automated-testing
description: Finds and runs the repository's existing tests for a change, and reports the real command output. Use when verifying a change, adding coverage, or before claiming work is complete. Does not add a new test framework or invent results.
icon: beaker
color: green
---

<!-- kit:mamdouh-engineering-kit -->

# Automated testing

Run the tests this repository already has. The result in the report is the result the command printed.

## Discover the runner

Search only until one runner is identified for the project you changed:

| Evidence | Command shape |
| --- | --- |
| `*Tests.csproj`, xUnit, NUnit, or MSTest | `dotnet test path/to/Tests.csproj --filter FullyQualifiedName~Name` |
| `package.json` scripts `test` | the script the repo documents (`npm test`, `pnpm test`) |
| `flutter test` layout, `test/*.dart` | `flutter test test/path/file_test.dart` |
| Jest or Vitest config | the package script, with a file path if the script accepts it |
| No test project | do not create one. Build the touched project and say no test exists |

Read the test file nearest the change and copy its naming, arrange style, and how it builds a tenant or a host.

## What to run

- The single test that covers the behavior, when it exists.
- The new test you added, then the closest existing test, when you added one.
- Do not run the entire solution when a project filter exists, unless the change is in shared code that many test projects use. Then run the test projects that reference that project, and say which you skipped.

## Adding a test

Add a test only when the user asked for coverage or the change is a bug that the current tests did not catch and an existing test project can host it.

- Use the existing framework and assertions (`Assert`, Shouldly, FluentAssertions — whichever the file imports).
- Build the subject the way the neighboring test does (WebApplicationFactory, a handler with fakes, Vue test utils, Nest testing module). Do not add a mocking library.
- Cover the case that failed: the tenant mismatch, the rounding, the null branch, the old client payload. One test that would have failed before the fix.
- Do not assert private methods. Call the public action, handler, procedure wrapper, or component event the product calls.

## Reporting

```markdown
## Command
[exact command]

## Exit code
[number]

## Summary
[the summary line the tool printed]

## Not run
[projects you did not run, and why]
```

If the command fails to start, the result is `NOT RUN` plus the error text. Do not write that the code "should pass."

A build (`dotnet build`, `npm run build`, `flutter analyze`) is reported as a build, not as a test.
