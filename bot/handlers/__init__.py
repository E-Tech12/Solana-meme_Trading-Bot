from .start import router as start_router
from .wallet import router as wallet_router
from.trade import router as trade_router
from .admin import router as admin_router

def register_handlers(dp):
    dp.include_router(start_router)
    dp.include_router(wallet_router)
    dp.include_router(trade_router)
    dp.include_router(admin_router)
    