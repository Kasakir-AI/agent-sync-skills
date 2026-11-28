# Go Concurrency and Test Patterns

## Bounded fan-out

This pattern uses the existing `golang.org/x/sync/errgroup` dependency if the project already has it. The generic helper requires Go 1.18 or later. Validate the limit before calling `SetLimit`. Each task owns a distinct output slot and stops promptly when its context ends.

```go
import (
    "context"
    "errors"

    "golang.org/x/sync/errgroup"
)

func mapBounded[In, Out any](
    ctx context.Context,
    items []In,
    limit int,
    work func(context.Context, In) (Out, error),
) ([]Out, error) {
    if limit < 1 {
        return nil, errors.New("concurrency limit must be positive")
    }
    group, workCtx := errgroup.WithContext(ctx)
    group.SetLimit(limit)
    results := make([]Out, len(items))
    for i, item := range items {
        if workCtx.Err() != nil {
            break
        }
        i, item := i, item // Supports older module language versions.
        group.Go(func() error {
            if err := workCtx.Err(); err != nil {
                return err
            }
            result, err := work(workCtx, item)
            if err != nil {
                return err
            }
            results[i] = result
            return nil
        })
    }
    if err := group.Wait(); err != nil {
        return nil, err
    }
    if err := ctx.Err(); err != nil {
        return nil, err
    }
    return results, nil
}
```

`Go` may block when the group is full. In a pipeline where producers need independently cancellable admission, use a fixed worker pool with a cancellation-aware send. `Wait` cancels the derived context even on success, so use the original context for subsequent steps.

## Reproduce and measure

- Suspect a cache hit? Use `go test -count=1 ./path/to/package`. Reproduce order-dependent failures with `go test -shuffle=on -count=1 ./path/to/package` and retain the printed seed.
- For a timer or cancellation test, synchronize the goroutine under test with a channel or use `testing/synctest` if the module toolchain supports it. Real network I/O makes a poor fit for virtual-time tests.
- For parsers and encoders, seed a fuzz test with valid and edge-case inputs, then run `go test -fuzz=FuzzDecode -fuzztime=30s ./path/to/package` for a package with that fuzz target.
- For performance work, start with `go test -run='^$' -bench=. -benchmem ./path/to/package` and compare the same workload, toolchain, and architecture before and after.
