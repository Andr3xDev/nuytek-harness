# Code smell catalog

Based on the smells of *Refactoring* (Fowler, 2nd edition), grouped by the families of Mäntylä's taxonomy. Each entry: what it is, how to detect it, and the refactoring that usually removes it. A smell is a signal to look closer, not proof of a bug; decide with the context.

## Contents

- Bloaters
- Change preventers
- Dispensables
- Couplers
- Misused object orientation
- Common extras

## Bloaters

Code that has grown too big to handle easily.

| Smell | Detect | Refactor |
|---|---|---|
| **Long Function** | Past the function threshold, or you need comments to separate its parts | Extract Function for each part you can name; Decompose Conditional; Replace Temp with Query |
| **Large Class** | Past the file threshold, many fields, many injected dependencies, or methods that use disjoint subsets of fields | Extract Class along the field groups; Extract Superclass only for a true "is-a" |
| **Long Parameter List** | More parameters than the threshold allows | Introduce Parameter Object; Preserve Whole Object; Replace Parameter with Query |
| **Data Clumps** | The same 2-4 values travel together through several signatures or fields | Extract Class / Introduce Parameter Object |
| **Primitive Obsession** | Strings or numbers standing for ids, money, status, units, email; validation of the same primitive repeated | Replace Primitive with Object (value type); enum or sealed type for closed sets |

## Change preventers

One change forces many edits.

| Smell | Detect | Refactor |
|---|---|---|
| **Divergent Change** | One class changes for several unrelated reasons ("for a new DB I edit these methods, for a new format these others") | Split Phase; Extract Class per reason to change |
| **Shotgun Surgery** | One change needs small edits in many classes | Move Function / Move Field so the knowledge lives together; Combine Functions into Class |
| **Repeated Switches** | The same `switch`/`if` chain over a type code appears in several places | Replace Conditional with Polymorphism, or one exhaustive switch over a sealed type in one place |

## Dispensables

Something that could go without loss.

| Smell | Detect | Refactor |
|---|---|---|
| **Duplicated Code** | The same rule or logic in two or more places | Extract Function; Slide Statements then extract; Pull Up Method |
| **Lazy Element** | A class or function that adds a name but no meaning (one-line wrapper, pass-through) | Inline Function / Inline Class |
| **Speculative Generality** | Parameters, hooks, abstract classes or interfaces "for the future" with one or no user | Collapse Hierarchy; Inline; Remove Dead Code; Change Function Declaration |
| **Dead Code** | Unreachable branches, unused parameters, functions or imports | Remove |
| **Data Class** | A class with only fields and accessors while its behavior lives in other classes | Move Function into it; Encapsulate Record. Fine for DTOs and plain records at the edges |
| **Comments (as deodorant)** | Comments that explain what a block does | Extract Function with a revealing name; Rename; Introduce Assertion |

## Couplers

Too much knowledge shared between units.

| Smell | Detect | Refactor |
|---|---|---|
| **Feature Envy** | A function that uses another object's data more than its own | Move Function to where the data is; Extract Function then move |
| **Insider Trading** | Two modules trading private details (reaching into each other's internals) | Move Function / Move Field; Hide Delegate; introduce an explicit interface |
| **Message Chains** | `a.getB().getC().getD()` | Hide Delegate; Extract Function and Move Function closer to the data |
| **Middle Man** | A class whose methods mostly delegate to another | Remove Middle Man; Inline Function |

## Misused object orientation

| Smell | Detect | Refactor |
|---|---|---|
| **Temporary Field** | A field only set and used in some situations, otherwise null | Extract Class for that situation; Introduce Special Case |
| **Refused Bequest** | A subclass that ignores or overrides away what it inherits | Replace Subclass with Delegate (composition) |
| **Alternative Classes with Different Interfaces** | Two classes doing the same job with different method names | Change Function Declaration; Extract Superclass or a shared interface |

## Common extras

Not in Fowler's list but frequent in agent-written code.

| Smell | Detect | Refactor |
|---|---|---|
| **Mysterious Name** | You need to read the body to know what a name means | Rename; if no good name exists, rethink the unit |
| **Mutable Data / Global Data** | Variables changed from many places, static or global mutable state, public writable fields | Encapsulate Variable; make it immutable; reduce scope |
| **Flag Argument** | A boolean parameter that selects behavior | Split into two functions; named arguments where available |
| **Swallowed Error** | Empty `catch`, `catch` that only logs and continues, returning a default that hides a failure | Handle, translate to the caller's abstraction, or rethrow with context |
| **Magic Value** | Unnamed numbers or strings with meaning | Named constant or domain type |
| **Deep Nesting** | Nesting past the threshold | Guard clauses (return early); Extract Function; Decompose Conditional |
| **Loops (that hide intent)** | A loop that filters, maps or accumulates | Replace Loop with Pipeline (collection operations) where it reads better |
