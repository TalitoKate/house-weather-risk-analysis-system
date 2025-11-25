# Tree Risk Prototype

## What is Tree Risk?
Tree risk refers to the potential for damage to property caused by nearby trees. This includes risks from falling branches, uprooted trees during storms, and root damage to foundations or infrastructure. Tree risk is especially important for houses surrounded by or close to large trees.

## How Does This Prototype Work?
This prototype uses geospatial data to identify trees near a given property (using Dutch postcode and house number). The number and proximity of trees are used to calculate a tree risk score, which is a factor in the overall house weather risk analysis.

- **Input:** Dutch postal code and house number
- **Output:** Tree risk score (0-100)
- **Data:** Open geospatial APIs (PDOK, Overpass)

## How to Use
1. This prototype is integrated as a service in the main risk analysis system.
2. When you analyze a property, the system automatically calculates tree risk based on the address.

## Why is Tree Risk Important?
- **Insurance:** Helps insurers assess the likelihood of tree-related damage.
- **Homeowners:** Identifies properties at risk from falling trees or branches.
- **Safety:** Encourages preventive maintenance (e.g., trimming or removing hazardous trees). 