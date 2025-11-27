<script setup>
const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <div class="max-w-3xl mx-auto space-y-4">
    <div class="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h2 class="text-sm font-semibold mb-3">기본 정보</h2>
      <dl class="grid grid-cols-2 gap-3 text-xs">
        <div>
          <dt class="text-slate-500">이름</dt>
          <dd class="font-medium">{{ props.userInfo.name }}</dd>
        </div>
        <div>
          <dt class="text-slate-500">학번</dt>
          <dd class="font-medium">{{ props.userInfo.studentId }}</dd>
        </div>
        <div>
          <dt class="text-slate-500">지역</dt>
          <dd class="font-medium">{{ props.userInfo.region }}</dd>
        </div>
        <div>
          <dt class="text-slate-500">반</dt>
          <dd class="font-medium">{{ props.userInfo.class }}</dd>
        </div>
        <div>
          <dt class="text-slate-500">생년월일</dt>
          <dd class="font-medium">{{ props.userInfo.birthdate || '-' }}</dd>
        </div>
        <div>
          <dt class="text-slate-500">전화번호</dt>
          <dd class="font-medium">{{ props.userInfo.phone || '-' }}</dd>
        </div>
        <div class="col-span-2">
          <dt class="text-slate-500">이메일</dt>
          <dd class="font-medium">{{ props.userInfo.email }}</dd>
        </div>
      </dl>
    </div>

    <div class="bg-white rounded-xl shadow-sm border border-slate-200 p-4 text-xs text-slate-600">
      <h2 class="text-sm font-semibold mb-2">메모</h2>
      <p>
        이 영역에는 추후 학생 개인 목표, TIL 링크, GitHub 주소 등
        마이페이지에 필요한 정보를 자유롭게 확장해서 넣을 수 있습니다.
      </p>
    </div>
  </div>
</template>