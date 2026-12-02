# Checked training examples

These targets come from the deterministic planner, not the trained model.

## train-supply-0-0

A jug contains one cup of water. A visitor drinks that last cup. Ada wants to serve one cup to Theo. More water is available in the kitchen if needed.

Target: Ada refills the jug with water. Ada pours one cup of water for Theo.

## train-supply-0-1

A jug contains one cup of water. Nobody drinks from it. Ada wants to serve one cup to Theo. More water is available in the kitchen if needed.

Target: Ada pours one cup of water for Theo.

## train-location-0-0

Ada leaves a book beside a bag in the kitchen. Theo carries the bag to the hall. Ada wants to collect the book.

Target: Ada retrieves the book from the kitchen.

## train-location-0-1

Ada leaves a book inside a bag in the kitchen. Theo carries the bag to the hall. Ada wants to collect the book.

Target: Ada retrieves the book from the hall.

## train-ownership-0-0

Ada is using a ruler that belongs to Ada. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Target: Ada puts away the ruler.

## train-ownership-0-1

Ada is using a ruler that belongs to Theo. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Target: Ada returns the ruler to Theo. Theo puts away the ruler.

## train-tools-0-0

There are two tools of the same kind on a table. Someone takes one away. Ada and Theo each need a spoon to begin work together. These tools are spoons. They can fetch one more if needed.

Target: Ada fetches one more spoon. Ada and Theo each take one spoon and begin together.

## train-tools-0-1

There are two tools of the same kind on a table. Both remain on the table. Ada and Theo each need a spoon to begin work together. These tools are spoons. They can fetch one more if needed.

Target: Ada and Theo each take one spoon and begin together.
