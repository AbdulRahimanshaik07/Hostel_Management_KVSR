# Room Allocation Logic

## Overview

The Hostel Management System supports two hostel blocks with gender-specific rooms and a capacity of 3 students per room.

## Block Structure

| Block   | Room Numbers | Gender | Capacity |
|---------|--------------|--------|----------|
| B-Block | B-101 to B-115 | Boys  | 3        |
| G-Block | G-201 to G-215 | Girls | 3        |

## Validation Rules

Before allocating a room to a student:

1. **Student must exist** – Roll number must be registered.
2. **Student must have gender** – Required for room matching (Male → Boys, Female → Girls).
3. **Room must be valid** – Only B-101 to B-115 or G-201 to G-215.
4. **Gender must match** – Male students → B-Block only; Female students → G-Block only.
5. **Room must not be full** – `occupied_count < 3` and `status != "Full"`.
6. **No duplicate allocation** – Student cannot be in the same room twice.

## Allocation Process

1. **Remove from old room (if any)**  
   If the student already has a room:
   - Remove roll number from `occupants`
   - Decrement `occupied_count`
   - Set `status = "Available"`

2. **Add to new room**
   - Append roll number to `occupants`
   - Increment `occupied_count`
   - If `occupied_count == 3`: set `status = "Full"`
   - Else: set `status = "Available"`

3. **Update student record**
   - Set `room_number` (e.g. `"B-101"`)
   - Set `block` (`"B"` or `"G"`)

## Room Model

```python
{
    "block": "B" | "G",
    "block_name": "B-Block" | "G-Block",
    "room_number": "B-101" | "G-201" | ...,
    "gender": "Boys" | "Girls",
    "capacity": 3,
    "occupants": ["ROLL1", "ROLL2", ...],
    "occupied_count": 0 | 1 | 2 | 3,
    "status": "Available" | "Full"
}
```

## Student Model (relevant fields)

```python
{
    "full_name": str,
    "roll_number": str,
    "gender": "Male" | "Female",  # Required for allocation
    "room_number": str | None,
    "block": "B" | "G" | None,
    ...
}
```

## Error Handling

| Condition              | Message                                                  |
|------------------------|----------------------------------------------------------|
| Student not found      | "Student not found"                                      |
| Student gender missing | "Student gender is not set..."                           |
| Gender mismatch        | "Gender mismatch: Student is X, but room is for Y."      |
| Room full              | "Room is full. Cannot allocate."                         |
| Already in room        | "Student is already in this room."                       |
| Invalid room           | "Invalid room number. Use B-101 to B-115 or G-201 to G-215." |

## Room Initialization

On application startup, `init_rooms()` creates 30 rooms if they do not exist:

- 15 rooms: B-101 through B-115 (B-Block, Boys)
- 15 rooms: G-201 through G-215 (G-Block, Girls)

Existing rooms are not duplicated.
