import { toast } from 'react-toastify';
import type { ReactNode } from 'react';

export const GRID_ROW_ANIM_TIME = 1.1;

export function delayedToast(delay_ms: number, msg: ReactNode, type: string, opts?: any) {
    const ms = GRID_ROW_ANIM_TIME * delay_ms;
    let defaults = {
            position: "bottom-center",
            autoClose: 2500,
            hideProgressBar: true,
            closeOnClick: true,
            pauseOnHover: false,
            draggable: true,
            progress: undefined,
            theme: 'light',
            ...opts,
        }
    const timer = setTimeout(() => {
        if (type === 'warn') {
            toast.warn(msg, defaults);
        } else {
            toast.info(msg, defaults);
        }
    }, ms);
    return () => clearTimeout(timer);
}