from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session

from app.crud.reservation import reservation_crud
from app.schemas.reservation import (
    ReservationCreate, ReservationDB, ReservationUpdate
)
from app.api.validators import (
    check_reservation_intersections, check_meeting_room_exists,
    check_reservation_before_edit
)

router = APIRouter()

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]

@router.post(
    '/',
    response_model=ReservationDB,
)
async def create_reservation(
    reservation: ReservationCreate,
    session: SessionDep,
):
    await check_meeting_room_exists(reservation.meetingroom_id, session)
    await check_reservation_intersections(
        # Так как валидатор принимает **kwargs,
        # аргументы должны быть переданы с указанием ключей.
        **reservation.model_dump(), session=session
    )

    reservation = await reservation_crud.create(reservation, session)
    return reservation

@router.get(
    '/',
    response_model=list[ReservationDB],
    response_model_exclude_none=True,
)
async def get_all_reservations(
    session: SessionDep,
):
    all_reservations = await reservation_crud.get_multi(session)
    return all_reservations

@router.patch('/{reservation_id}', response_model=ReservationDB)
async def update_reservation(
    reservation_id: int,
    obj_in: ReservationUpdate,
    session: SessionDep,
):
    # Проверяем, что запрошенный объект бронирования существует.
    reservation = await check_reservation_before_edit(
        reservation_id, session
    )
    # Проверяем, что нет пересечений с другими бронированиями.
    await check_reservation_intersections(
        # Новое время бронирования, распакованное на ключевые аргументы.
        **obj_in.model_dump(),
        # id обновляемого объекта бронирования:
        reservation_id=reservation_id,
        # id переговорки:
        meetingroom_id=reservation.meetingroom_id,
        session=session
    )
    reservation = await reservation_crud.update(
        db_obj=reservation,
        # На обновление передаём объект класса ReservationUpdate.
        obj_in=obj_in,
        session=session,
    )
    return reservation


@router.delete(
    '/{reservation_id}',
    response_model=ReservationDB,
)
async def delete_reservation(
    reservation_id: int,
    session: SessionDep,
):
    reservation = await check_reservation_before_edit(reservation_id, session)
    reservation = await reservation_crud.remove(reservation, session)
    return reservation

