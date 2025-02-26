from uuid import UUID


class Shift:
    cashier_id: UUID
    receipts: list[UUID]    #Receipt UUIDs