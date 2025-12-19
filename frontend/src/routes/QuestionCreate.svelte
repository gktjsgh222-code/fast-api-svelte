<script>
    import { push } from 'svelte-spa-router'
    import fastapi from '../lib/api'
    import Error from '../components/Error.svelte';

    let error = {detail:[]}
    let subject = ''
    let content = ''

    function post_question(event) {
        event.preventDefault()

        let url = "/api/question/create"
        let params = {
            subject : subject,
            content : content,
            category_code : 'QNA',
        }

        fastapi('post', url, params,
            (json) => {
                push("/")
            },
            (json_error) => {
                error = json_error 
            }
        )
    }
</script>

<div class="container">
    <h5 class="my-3 border-bottom pb-2">질문 작성하기</h5>
    <Error error={error} />
    <form method="post" class="my-3">
        <div class="mb-3">
            <label for="subject">제목</label>
            <input type="text" class="form-control" bind:value={subject}>
        </div>
        <div class="mb-3">
            <label for="content">내용</label>
            <textarea class="form-control" bind:value={content} style="min-height: 150px; max-height: 500px; resize: vertical;"></textarea>
        </div>
        <div class="d-flex">
            <button class="btn btn-primary ms-auto" on:click={post_question}>저장</button>
            <button type="button" class="btn btn-primary ms-1" on:click={() => push("/")}>취소</button>
        </div>
    </form>
</div>