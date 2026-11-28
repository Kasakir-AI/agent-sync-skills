# Typed PHP and PHPUnit examples

## Parse before constructing domain values

Match the existing namespace and autoload configuration. This example validates the application format for an address while allowing the caller to handle errors without exposing the raw value. Address ownership requires a separate confirmation flow.

```php
<?php

declare(strict_types=1);

namespace App\Value;

final class EmailAddress
{
    public function __construct(public readonly string $value)
    {
        if (filter_var($value, FILTER_VALIDATE_EMAIL) === false) {
            throw new \InvalidArgumentException('Enter a valid email address.');
        }
    }
}
```

At a request boundary, check that the input exists and is a string before constructing the object. Use framework validation when it already expresses the project's accepted address format.

## Exercise the boundary with a data provider

Use the attribute form on PHPUnit versions that support it. Keep providers public and static, with each dataset supplying one argument array. Providers run before test setup, so use them for input values rather than fixtures that depend on the test instance.

```php
<?php

declare(strict_types=1);

namespace App\Tests\Value;

use App\Value\EmailAddress;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class EmailAddressTest extends TestCase
{
    public function testPreservesValidAddress(): void
    {
        $email = new EmailAddress('user@example.com');

        self::assertSame('user@example.com', $email->value);
    }

    #[DataProvider('invalidAddresses')]
    public function testRejectsInvalidAddress(string $value): void
    {
        $this->expectException(\InvalidArgumentException::class);

        new EmailAddress($value);
    }

    /** @return array<string, array{string}> */
    public static function invalidAddresses(): array
    {
        return [
            'empty' => [''],
            'missing domain' => ['user@'],
            'embedded space' => ['some user@example.com'],
        ];
    }
}
```

For services, use stubs to supply indirect inputs and mocks when the interaction itself is part of the behavior. Test SQL, constraints, and transaction behavior with an integration test against the supported database engine.

[PHPUnit documentation](https://docs.phpunit.de/)
