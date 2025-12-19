<script>
    import { push } from 'svelte-spa-router'
    import fastapi from '../lib/api'
    import Error from '../components/Error.svelte';

    export let params = {}
    const free_id = params.free_id

    let error = {detail:[]}
    let subject = ''
    let content = ''

    fastapi('get', "/api/free/detail/" + free_id, {}, (json => {
        subject = json.subject
        content = json.content
    }))

    function update_free(event) {
        event.preventDefault()

        let url = "/api/free/update"
        let params = {
            free_id : free_id,
            subject : subject,
            content : content,
        }

        fastapi('put', url, params,
            (json) => {
                push("/free/detail/" + free_id)
            },
            (json_error) => {
                error = json_error 
            }
        )
    }
</script>

<div class="container">
    <h5 class="my-3 border-bottom pb-2">게시글 수정하기</h5>
    <Error error={error} />
    <form method="post" class="my-3">
        <div class="mb-3">
            <label for="subject">제목</label>
            <input type="text" class="form-control" bind:value={subject}>
        </div>
        <div class="mb-3">
            <label for="content">내용</label>
            <textarea class="form-control" bind:value={content}></textarea>
        </div>
        <div class="d-flex">
            <button class="btn btn-primary ms-auto" on:click={update_free}>수정</button>
            <button type="button" class="btn btn-primary ms-1" on:click={() => push("/free/detail/" + free_id)}>취소</button>
        </div>
    </form>
</div>