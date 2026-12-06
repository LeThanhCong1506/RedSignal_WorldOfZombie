> Nguồn: instructions://eca-graph. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# ECA Graph Editing

## Block Basics

-   `type`: short code (a, v, e, ife1, fna)
-   `typeName`: semantic meaning from type's short code (use this to understand logic).  Don't set.
-   `inputs`: 1 - statement inputs (ife1's D input) 2 - value inputs link a valuation block that have a return value
-   `fields`: for const value, varname and etc.
-   `extra`: special structure to define something
-   `next`: next statement input.
   
## Read Config

### Reading tools

- block type schema
  - eca-get-block-type
- block preset config
  - eca-block-config-list
  - eca-block-config-get
- api definition
  - eca-get-action
  - eca-get-valuation 
  - eca-get-event
  - eca-get-type 

For list/discovery tools with API platform filtering, `apiTarget` is required. `server` includes server-only plus both, `client` includes client-only plus both, and `both` returns only APIs shared by both.

`eca-graph-get` returns `graphData.platform` as a string: `client`, `server`, or `both`. The underlying ECA meta stores numeric platform values internally.

### graphData: `ownerType` vs `componentTypes`

`eca-graph-get` returns two type fields in `graphData` that are easy to confuse but mean different things:

- **`ownerType`** — the *event owner type*: which type this graph's events belong to. Persisted as the file's `meta.subType`. Change it only when the graph's event ownership changes.
- **`componentTypes`** — the *"this entity" component type(s)*: it determines the output type of the `this_entity` (`ent`) block, and therefore which API actions/valuations/events are offered in the toolbox and block search for `this`. This is the field you usually want when "the expected blocks/APIs aren't available on the this-entity".
  - It is an `&`-joined list, e.g. `PlayerComponent&Entity`, meaning `this` simultaneously has all of those component types.
  - When unset it falls back to `ownerType`.

To change `componentTypes` (create-time value can be set via `eca-create`'s `componentType`, but afterwards use this tool):

- **`eca-graph-set-component-types (fileId, componentTypes)`** — sets `graphData.componentTypes`. Accepts a single type or an `&`-joined combination. Works whether or not the file is open in the editor; marks the file dirty (save with `asset-save`). Unknown type names come back as non-blocking `warnings`. There is no separate tool to change `ownerType`.


### Recommend

- make sure block type schema is read via eca-get-block-type tool before adding/editting it.
- check block preset, use them instead of directly use a/v/e
- don't use deperecated api (level 10, 11)
- level 3 api is for internal use.

## Graph Operations

### Read

-   `eca-graph-get (depth=0)`
-   `eca-graph-get-block`
-   `eca-block://fileId/blockId`

### Modify 

-   Prefer `eca-graph-apply-operations` for any edit that is more than one tiny surgical change
-   addBlock / connect / setField / setExtraState / disconnect

## Preferred mutation path

Think of the graph tools in two layers:

- `eca-graph-apply-operations`: default entry point for real edits, batching, tempId chaining, and safer save behavior
- low-level block tools: debugging helpers or single-step surgical changes

Recommended workflow:

1. Read graph or target block.
2. Read block schema / config if you will create or reshape blocks.
3. Plan the full mutation.
4. Execute once with `eca-graph-apply-operations`.
5. Validate with `eca-check-export`.

## Common Block Types

Only keep the blocks that are used most often. For the full schema, use `eca-get-block-type`.

### Generic API

- action api: `a`
- valuation api: `v`
- event: `e`

### Literals and Selectors

- int / float / string / bool / null: `ipi`, `ipf`, `ipt`, `ipb`, `nul`
- this entity: `ent`
- entity picker: `pke`
- type id / component id: `tyi`, `tyc`

### Operators and Helpers

- arithmetic / compare / logic: `opa`, `opc`, `opl`
- cast value as type: `tya`
- number to string: `n2s`

### Control Flow

- if / if-else / if-elseif: `ife1`
- while / for / foreach: `lpw`, `lpi`, `lpe`
- break / continue: `lpb`, `lpc`

### Variables

- graph variable get / set: `grg`, `grs`
- local variable define / get / set: `lcd`, `lcg`, `lcs`

### Entity and Global Properties

- property get / set: `prg`, `prs`
- global property get / set: `glg`, `gls`
- property id picker: `gpi`

> **Property token format (field `P`).** The `P` field on `prg`/`prs`/`glg`/`gls`/`gpi` is **not** a plain property name. It is a colon-separated token `"PropertyName:ComponentName"` — **property first**, then the owning component/type (e.g. `"IsMovementLocked:SpawnBox"`). This is the reverse order of the facade's `ecaProps.ComponentName.PropertyName` dot form used by `asset-entity-update`; that dot form does **not** work inside the graph. Discover valid tokens from the property owner's type via `eca-get-type` (a property's `Name` + its owning type's `Name`). For chained access (`X > 1`) each `P2..P{X}` uses the same `"PropertyName:ComponentName"` format.

### Collections

- list get / set / append / insert: `lig`, `lis`, `lia`, `lii`
- list / map create: `lic`, `lid`
- tuple get / set: `tug`, `tus`

### Functions and External Calls

- define function: `fna`, `fnv`
- call function: `fca`, `fcv`
- return: `fnr`
- external action / valuation call: `exa`, `exv`

### Custom Events

- receive: `slr`
- send: `slsv4`



## Graph Variables

-   use only varid to refer graph variable
-   get: grg
-   set: grs
-   definition/list tool
    -   eca-graph-list-variables
    -   eca-graph-add-variable
    -   eca-graph-remove-variable


## Local Variables

### Definition Sources

-   Event parameters (always OutVar)
-   Action OutVar parameters (`extraState.O[i] = "o"`)
-   Function parameters
-   Loop variables (`for`, `foreach`)
-   Explicit definition via `lcd`

### vardefId Rule

    vardefId = definingBlockId + fieldName

### Reference Blocks

-   Get: `lcg`
-   Set: `lcs`

Required fields: - `extraState = vardefId` - `fields.VR = variable name`

### Scope Rules

Valid scope: - Blocks after the definition (next chain) - Inside child
statement blocks (e.g. function body, loop body)

Invalid scope: - Blocks before the definition - Sibling branches - Other
top-level trees - Value inputs on the same defining block

### Rebinding Behavior

1.  Resolve by `vardefId`
2.  If invalid, fallback to name-based lookup within scope
3.  If still unresolved, marked as out-of-scope


## Functions

-   define: fna / fnv
-   call: fca / fcv
-   return: fnr

## External Calls

-   call action function: exa
-   call valuation function: exv

Requires: - input H (target entity)

## Custom Events

### Receive

-   type: slr

### Send

-   type: slsv4
-   input ow = target entity

## Common Errors

  Error                Cause
  -------------------- ----------------------
  missing fileId       not provided
  empty block params   invalid extraState.X
  connect failed       wrong input key
  tempId error         wrong order

## Recommended Workflow

1.  Read graph
2.  Plan operations
3.  Use `eca-graph-apply-operations`
4.  Validate with `eca-check-export`

