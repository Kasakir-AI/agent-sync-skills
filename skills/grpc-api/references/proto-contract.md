# Example Proto Contract

This proto defines a unary read and a resumable server stream. Add generator-specific options, such as `go_package`, according to the repository's code generation configuration.

```protobuf
syntax = "proto3";

package directory.v1;

import "google/protobuf/timestamp.proto";

service Directory {
  rpc GetUser(GetUserRequest) returns (GetUserResponse);
  rpc WatchUsers(WatchUsersRequest) returns (stream WatchUsersResponse);
}

message GetUserRequest {
  string id = 1;
}

message GetUserResponse {
  User user = 1;
}

message User {
  reserved 2;
  reserved "legacy_alias";

  string id = 1;
  optional string display_name = 3;
  google.protobuf.Timestamp updated_at = 4;
}

message WatchUsersRequest {
  // Omit to start at the current position.
  optional string resume_token = 1;
}

message WatchUsersResponse {
  User user = 1;
  // Resume after this event. Persist the token after applying the update.
  string resume_token = 2;
}
```

Document the replay window, what status callers receive for expired cursors, and how they recover. Make stream consumers tolerant of duplicate events if reconnecting can replay an update. If deletions are part of the stream contract, represent them explicitly.
