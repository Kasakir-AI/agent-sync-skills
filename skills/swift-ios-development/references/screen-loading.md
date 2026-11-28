# Screen loading and test patterns

For an iOS 17+ SwiftUI screen, give the view ownership and scope the request to its current input. This example uses a sendable dependency and tests the real model with an in-memory loader.

```swift
import Foundation
import SwiftUI

@MainActor
@Observable
final class ItemModel {
    enum Phase: Equatable {
        case idle
        case loading
        case loaded(String)
        case failed
    }

    private(set) var phase = Phase.idle
    private let loadTitle: @Sendable (UUID) async throws -> String

    init(loadTitle: @escaping @Sendable (UUID) async throws -> String) {
        self.loadTitle = loadTitle
    }

    func load(id: UUID) async {
        guard !Task.isCancelled else { return }
        phase = .loading
        do {
            let title = try await loadTitle(id)
            try Task.checkCancellation()
            phase = .loaded(title)
        } catch is CancellationError {
            // The view owns the task. A replacement load controls the next phase.
        } catch {
            guard !Task.isCancelled else { return }
            phase = .failed
        }
    }
}

@MainActor
struct ItemScreen: View {
    @State private var model: ItemModel
    let id: UUID

    init(id: UUID, loadTitle: @escaping @Sendable (UUID) async throws -> String) {
        self.id = id
        self.model = ItemModel(loadTitle: loadTitle)
    }

    var body: some View {
        Group {
            switch model.phase {
            case .idle, .loading:
                ProgressView()
            case .loaded(let title):
                Text(title)
            case .failed:
                Text("Couldn’t load item")
            }
        }
        .task(id: id) { await model.load(id: id) }
    }
}
```

When supplying initial state in a view initializer, leave the property without an inline default and initialize the other stored properties first. This also supports the Xcode 27 State macro. Keep the dependency stable for the view's identity. When additional callers can start loads without canceling previous ones, track the current request and reject stale completions. If a dependency can cancel independently while the screen remains visible, define which phase the screen should show.

```swift
import Foundation
import Testing
@testable import MyApp

@Test @MainActor
func itemLoadPublishesTitle() async {
    let model = ItemModel { _ in "Field notes" }
    await model.load(id: UUID())
    #expect(model.phase == .loaded("Field notes"))
}
```

- [Swift concurrency migration guide](https://www.swift.org/migration/)
- [Xcode test targets and frameworks](https://developer.apple.com/documentation/xcode/adding-tests-to-your-xcode-project)
- [SwiftUI State and ContentBuilder migration](https://developer.apple.com/documentation/technotes/tn3211-resolving-swiftui-source-incompatibilities-for-state-and-contentbuilder)
