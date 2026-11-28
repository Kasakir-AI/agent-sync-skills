---
name: swift-ios-development
description: Build and maintain Swift apps with SwiftUI, UIKit, structured concurrency, and Swift Package Manager. Use when changing iOS app code, migrating Swift or Xcode settings, integrating packages, or writing unit and UI tests.
---

# Swift and iOS development

## Check the target first

- Identify the workspace or project, shared scheme, test plan, deployment target, SDK, and Swift language mode. For packages, also check the tools version and supported platforms in `Package.swift`. Compiler version, language mode, and OS API availability are separate constraints.
- Keep the existing app lifecycle, navigation, and dependency boundaries. Prefer a focused availability fallback to raising deployment targets for a single API.
- For Swift packages, use explicit product dependencies when a product's name differs from its package. Follow the repo's resolution policy and check whether changes belong in the app's `Package.resolved`.

## SwiftUI and UIKit

- Keep local value state in `@State` and pass `@Binding` for child edits. For iOS 17 and later, use `@Observable` for observable reference models, `@State` where the view owns the instance, and `@Bindable` when controls need bindings. Inject shared models above all consumers, including previews.
- On older targets, use `ObservableObject` with `@StateObject` for ownership and `@ObservedObject` for an injected instance. Keep existing Combine pipelines where they already model publisher-based events. Retain cancellables for the intended lifetime and respect UI actor isolation at delivery.
- Use `.task(id:)` for asynchronous work associated with a view and a changing input. Check cancellation before applying results. Keep navigation identifiers stable with `NavigationStack` and value-based destinations where available.
- In UIKit, configure the view hierarchy and constraints in `viewDidLoad` or `loadView` as appropriate. Use safe areas, semantic colors, Dynamic Type, and accessibility identifiers for UI automation. Scope observers and tasks to the screen lifecycle. In reusable cells, cancel old requests and verify the represented item before applying results.

## Isolation and dependencies

- Isolate UI mutations to `@MainActor`. Inspect default actor isolation and concurrency settings before adding annotations. In Swift 6.2 and later, `nonisolated async` can run on the caller's actor with the applicable setting. Use `@concurrent` when supported and an operation needs to leave that actor.
- Use structured child tasks via `async let` for a fixed set of independent operations or task groups for dynamic work. An unstructured `Task` inherits actor context where applicable and needs an explicit lifetime. Async code can still block UI if it performs synchronous CPU work on the main actor.
- Protect shared mutable state with an actor when appropriate. Recheck assumptions after any suspension because another task may have modified actor state. Prefer sendable value types when crossing isolation domains and resolve strict concurrency errors at the boundary.
- Inject clients, stores, and clocks at the boundary where tests need control. Validate HTTP status before decoding, and give cancellation, empty results, and real failures distinct handling. For callback bridges, ensure a checked continuation resumes exactly once across success, failure, and any cancellation path.

See [Screen loading and test patterns](references/screen-loading.md) for a cancellation-aware model and a unit test.

## Verify through the real target

```sh
xcodebuild -list
xcodebuild -scheme MyApp -showdestinations
xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,id=SIMULATOR_UDID' test
swift test
```

Use the actual scheme and simulator ID, add `-workspace MyApp.xcworkspace` or `-project MyApp.xcodeproj` when needed, and use `swift test` for packages that can run on the host.

- For new unit tests on a compatible toolchain, use Swift Testing (`import Testing`, `@Test`, `#expect`). Follow existing XCTest conventions where appropriate. Use XCTest and XCUIAutomation for UI tests, with stable identifiers and bounded expectations.
- Make parallel tests independent. Replace real time, network, and shared persistent stores with per-test dependencies where the behavior permits it.
- For features that touch OS permissions or distribution, verify entitlements, usage strings, and applicable privacy manifests on the actual target. Test features that depend on unavailable simulator hardware on a device.
