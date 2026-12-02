<script setup>
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import TelegramLink from "../components/TelegramLink.vue";
</script>

<template>
  <PageTitle title="Telegram" />

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <TelegramLink />
    <SectionCard title="How to use the bot">
      <ol class="list-decimal space-y-1 pl-5 text-sm text-ink-gray-6">
        <li>Link your account with the code above.</li>
        <li>Send a voice note such as "I spent 200 on Zomato".</li>
        <li>To charge a dependent, say their name: "Kid2 spent 100 on snacks".</li>
        <li>The bot records the expense and replies with a summary and the budget or pocket money left.</li>
      </ol>
    </SectionCard>
  </div>
</template>
