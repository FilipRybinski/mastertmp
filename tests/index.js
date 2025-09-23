#!/usr/bin/env node

const CompleteTestRunner = require("./run-all-tests");


if (
  process.argv
    .length === 2
) {

  const runner =
    new CompleteTestRunner();
  runner
    .runCompleteTest()
    .catch(
      (error) => {

        process.exit(
          1
        );
      }
    );
} else {

}
