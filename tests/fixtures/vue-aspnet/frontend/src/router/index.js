import Vue from "vue";
import VueRouter from "vue-router";

Vue.use(VueRouter);

export default new VueRouter({
  routes: [
    { path: "/invoices", component: () => import("../views/Invoices.vue") },
    { path: "/pos", name: "pos", component: () => import("../views/Pos.vue") },
  ],
});
