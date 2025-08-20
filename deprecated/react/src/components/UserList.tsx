import {
  useEffect,
  useState,
} from "react";

type User = {
  id: number;
  name: string;
  email: string;
  website: string;
};

export const UserList =
  () => {
    const [
      users,
      setUsers,
    ] = useState<
      User[]
    >([]);

    useEffect(() => {
      fetch(
        "https://jsonplaceholder.typicode.com/users"
      )
        .then(
          (res) =>
            res.json()
        )
        .then(
          setUsers
        );
    }, []);

    return (
      <div>
        <h2>
          User List
        </h2>
        <ul>
          {users.map(
            (
              user
            ) => (
              <li
                key={
                  user.id
                }
              >
                {
                  user.name
                }{" "}
                –{" "}
                {
                  user.email
                }{" "}
                –{" "}
                {
                  user.website
                }
              </li>
            )
          )}
        </ul>
      </div>
    );
  };
