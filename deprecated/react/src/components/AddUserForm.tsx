import { useState } from "react";

export const AddUserForm =
  () => {
    const [
      name,
      setName,
    ] =
      useState("");
    const [
      email,
      setEmail,
    ] =
      useState("");
    const [
      submitted,
      setSubmitted,
    ] =
      useState(
        false
      );

    const handleSubmit =
      (
        e: React.FormEvent
      ) => {
        e.preventDefault();
        setSubmitted(
          true
        );
      };

    return (
      <form
        onSubmit={
          handleSubmit
        }
      >
        <h2>
          Add User
        </h2>
        <input
          placeholder="Name"
          value={
            name
          }
          onChange={(
            e
          ) =>
            setName(
              e
                .target
                .value
            )
          }
          required
        />
        <input
          placeholder="Email"
          value={
            email
          }
          onChange={(
            e
          ) =>
            setEmail(
              e
                .target
                .value
            )
          }
          required
        />
        <button type="submit">
          Add
        </button>

        {submitted && (
          <p>
            User "
            {name}"
            with
            email "
            {email}"
            added
            (mock).
          </p>
        )}
      </form>
    );
  };
