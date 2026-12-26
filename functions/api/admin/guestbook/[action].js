import { performGuestbookAction } from '../guestbook.js';

// 显式的 Pages 动态路由：/approve、/reject、/delete 均先验站主身份。
export async function onRequestPost({ request, env, params }) {
  return performGuestbookAction(request, env, params.action);
}
