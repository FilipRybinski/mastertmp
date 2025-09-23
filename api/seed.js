const fs = require("fs");
const path = require("path");

const OUTPUT =
  path.join(
    __dirname,
    "db.json"
  );

function mulberry32(
  seed
) {
  return function () {
    let t =
      (seed += 0x6d2b79f5);
    t = Math.imul(
      t ^
        (t >>> 15),
      t | 1
    );
    t ^=
      t +
      Math.imul(
        t ^
          (t >>> 7),
        t | 61
      );
    return (
      ((t ^
        (t >>>
          14)) >>>
        0) /
      4294967296
    );
  };
}

function generate() {
  const categories =
    [
      {
        id: 1,
        name: "Electronics",
      },
      {
        id: 2,
        name: "Books",
      },
      {
        id: 3,
        name: "Clothing",
      },
      {
        id: 4,
        name: "Home",
      },
      {
        id: 5,
        name: "Toys",
      },
      {
        id: 6,
        name: "Sports",
      },
      {
        id: 7,
        name: "Beauty",
      },
      {
        id: 8,
        name: "Garden",
      },
    ];

  const rng =
    mulberry32(
      123456
    );
  const products =
    [];
  const reviews =
    [];

  const makePrice =
    () =>
      Math.round(
        (5 +
          rng() *
            995) *
          100
      ) / 100;

  const adjectives =
    [
      "Ultra",
      "Smart",
      "Eco",
      "Pro",
      "Lite",
      "Max",
      "Nano",
      "Soft",
      "Hard",
      "Prime",
    ];
  const nouns = [
    "Headphones",
    "Phone",
    "Shirt",
    "Jacket",
    "Lamp",
    "Mixer",
    "Backpack",
    "Novel",
    "Ball",
    "Watch",
  ];

  const totalProducts = 5000;
  let reviewId = 1;

  const IMG_W = 640;
  const IMG_H = 480;

  const buildImageUrl =
    (id) =>
      `https://picsum.photos/seed/product-${id}/${IMG_W}/${IMG_H}`;

  for (
    let i = 1;
    i <=
    totalProducts;
    i++
  ) {
    const catId =
      ((i - 1) %
        categories.length) +
      1;
    const name = `${
      adjectives[
        i %
          adjectives.length
      ]
    } ${
      nouns[
        i %
          nouns.length
      ]
    } ${i}`;
    const price =
      makePrice(i);
    const inStock =
      i % 3 !== 0;

    const product =
      {
        id: i,
        name,
        categoryId:
          catId,
        price,
        inStock,
        image:
          buildImageUrl(
            i
          ),
        description: `High-quality ${name} for everyday use. Item #${i}.`,
      };
    products.push(
      product
    );

    const numReviews =
      2 +
      Math.floor(
        rng() * 3
      );
    for (
      let r = 0;
      r <
      numReviews;
      r++
    ) {
      const rating =
        3 +
        Math.floor(
          rng() * 3
        );
      reviews.push({
        id: reviewId++,
        productId:
          i,
        rating,
        comment: `Review ${
          r + 1
        } for product ${i}`,
      });
    }
  }

  const data = {
    categories,
    products,
    reviews,
  };
  fs.writeFileSync(
    OUTPUT,
    JSON.stringify(
      data,
      null,
      2
    ),
    "utf-8"
  );

}

generate();
