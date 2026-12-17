---
name: flutter-clean-architecture
description: Implements Flutter and Dart changes in the architecture the app already uses. Use when editing Dart widgets, state, repositories, or use cases. Does not generate a new clean-architecture folder layout or add pub packages.
paths:
  - "**/*.dart"
---

<!-- kit:mamdouh-engineering-kit -->

# Flutter

"Clean architecture" in this kit means the boundaries the app already has. It does not mean creating `domain`, `data`, and `presentation` trees.

## Before editing

1. Read `pubspec.yaml` dependencies and the SDK constraint. That is the allowed toolkit.
2. Open the nearest feature and name its state pattern: Bloc, Cubit, Riverpod, Provider, ChangeNotifier, or setState in the widget.
3. See how it calls the API: a repository class, a Dio/http service, or Retrofit-style client. Reuse it.
4. See how errors reach the UI: a failure type, exceptions, or status codes on a result object.

## Changes

- Put a new screen beside the feature it belongs to, using that feature's widget and state style.
- A business rule that the server already enforces stays on the server. Duplicate it on the device only when this feature already calculates the same rule offline and the task is that calculation.
- Map JSON with the converter the feature uses (`json_serializable`, `freezed`, or manual `fromJson`). A new field is optional in `fromJson` if older cached payloads may omit it.
- Close `TextEditingController`, `ScrollController`, animation controllers, and stream subscriptions the way the neighboring `StatefulWidget` or Bloc does.
- Navigation uses the existing router (`go_router`, `Navigator`, or auto_route). Do not push a raw route if the app names routes.

## Data

- Do not store secrets in source. Tokens stay in the storage the app already uses.
- If the app is multi-tenant, the repository method takes the tenant the existing client injects. Do not add a tenant parameter the API does not accept.
- Dates: use the parse format the existing models use. Do not switch a feature to a new date package.

## Do not

- Run `flutter create` or add a package (`freezed`, `riverpod`, `dio`) that is not in `pubspec.yaml`.
- Reformat the package or change `analysis_options.yaml`.
- Wrap a single function in a use-case class if the feature calls repositories directly.
- Change `BuildContext` usage across an async gap without the mounted check the file already uses.

## Output

Name the pattern you followed, the files changed, and the `flutter test` or `flutter analyze` command you ran, with the exit code. If you did not run it, write `NOT RUN`.
